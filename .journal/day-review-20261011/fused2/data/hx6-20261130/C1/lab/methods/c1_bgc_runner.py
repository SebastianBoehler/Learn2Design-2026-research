#!/usr/bin/env python3
"""C1 runner for bgc (runner kind): BASE's pipeline (hx5_runner, CT1 global policy 0.40, S2fTX tail) whose racing
module is hx6-lab/methods/bgc.py (embedded below), plus three RaceContext methods the module uses to compile the
low-fidelity engine in a background thread inside the clock:

  ctx.lowfi_compile_async(Z, nfreq)  start a thread that runs ctx.eval_z_lowfi(Z, nfreq) once (builds + compiles)
  ctx.lowfi_ready()                  True once that thread finished
  ctx.lowfi_compile_wait()           join; (elapsed s at finish, error repr or None)

The clock is the objective's wall clock, so compile time still counts; only the GPU's idle time is reused. The
low-fi value is never scored. Everything else is BASE's runner, call for call.

    python c1_bgc_runner.py <CT1/S2fTX flags>     (LAB_SRC = deployed src/ root)
"""
import base64
import os
import sys
import threading
from pathlib import Path

METHOD_CODE = base64.b64decode("IiIiQzEgUjEgYmdjOiBoaWRlIHRoZSBsb3ctZmlkZWxpdHkgY29tcGlsZSBiZWhpbmQgZnVsbC1maWRlbGl0eSB3b3JrLCB0aGVuIEJBU0UncyByYWNlIHdpdGggYW4gZWFybHkgc3dpdGNoLgoKQkFTRSBibG9ja3MgfjEwMCBzIGF0IHRoZSBzdGFydCBjb21waWxpbmcgdGhlIDEwLWZyZXF1ZW5jeSBlbmdpbmUgKGZpcnN0IGxvd2ZpIGNhbGwpLCB3aXRoIHRoZSBHUFUgaWRsZSwgYW5kIGxvZ3MgaXRzCmZpcnN0IGZ1bGwtZmlkZWxpdHkgdmFsdWUgb25seSBhdCB+MjgwIHMgb2YgYSAxLDIwMC1zIHJ1bi4gSGVyZSBhIGJhY2tncm91bmQgdGhyZWFkIChydW5uZXItcHJvdmlkZWQpIGRvZXMgdGhhdCBmaXJzdCBsb3dmaSBjYWxsCihYTEEgY29tcGlsZSBpcyBDUFUgd29yaykgd2hpbGUgdGhlIG1haW4gdGhyZWFkIHJ1bnMgZmZyYWNlJ3MgZnVsbC1maWRlbGl0eSBoZWFkIG9uIGFsbCBzdGFydHMgKDEwMjQgeCA2IGZyb3plbiBzdGVwcwotPiAyNTYgeCAyMCAtPiA2MyByb3dzKSBhbmQgcG9saXNoZXMgdGhvc2UgNjMgdW50aWwgdGhlIGNvbXBpbGUgZW5kcy4gVGhlbiBCQVNFJ3MgbG93LWZpIGhhbHZpbmcgcmFjZSBvbiBhbGwgMTAyNApzdGFydHMgKDUwIGZyb3plbiBzdGVwcyBwZXIgcnVuZywgMTAyNCAtPiAxMjgpLCBzd2l0Y2hpbmcgdG8gZnVsbCBmaWRlbGl0eSBhcyBzb29uIGFzIHRoZSBoYWx2aW5nIHJlYWNoZXMgMTI4CihubyBleHRyYSBsb3ctZmkgc3RlcHMpLiBGaW5hbCBwb29sOiA0OCBiZXN0IHJhY2Ugc3Vydml2b3JzIChmdWxsLWZpIHJlLXJhbmspICsgMTYgYmVzdCBoZWFkIHJvd3MsIEJBU0UncyBkZXNjZW50LgoiIiIKaW1wb3J0IHRpbWUKCmltcG9ydCBudW1weSBhcyBucAoKRklEID0gMTAKSEVBRF9SVU5HUyA9ICgoNiwgMjU2KSwgKDIwLCA2MykpICAjIGZ1bGwtZmlkZWxpdHkgKHN0ZXBzLCBzdXJ2aXZvcnMpOyA2MyByb3dzIGtlZXAgdGhlIGhlYWQgb3V0IG9mIHRoZSA2NC1yb3cgdHJhY2tlcgpOX1JBQ0UsIE5fSEVBRCA9IDQ4LCAxNgpZSUVMRF9TID0gMC4yNSAgIyBzbGVlcCBhZnRlciBlYWNoIDYzLXJvdyBmdWxsLWZpIGNhbGwgd2hpbGUgY29tcGlsaW5nOiB0aGUgR1BVIGNhbGwgc3RhcnZlcyB0aGUgY29tcGlsZSB0aHJlYWQKSEVBRF9NQVggPSAwLjMxICAjIG9mIHRoZSBwaGFzZTogYWZ0ZXIgdGhpcyB0aGUgaGVhZCBzdG9wcyBhbmQgdGhlIG1haW4gdGhyZWFkIG9ubHkgd2FpdHMgZm9yIHRoZSBjb21waWxlClNXSVRDSF9MQVRFU1QgPSAwLjYyICAjIG9mIHRoZSBwaGFzZTogc3RvcCB0aGUgcmFjZSBoZXJlIGV2ZW4gaWYgaXQgaGFzIG5vdCByZWFjaGVkIDEyOAoKCmRlZiBzZWFyY2goY3R4KToKICAgIGxiID0gbnAuYXNhcnJheShjdHgubGIsIGZsb2F0KTsgdWIgPSBucC5hc2FycmF5KGN0eC51YiwgZmxvYXQpCiAgICBzcGFuID0gdWIgLSBsYgogICAgdG0gPSBucC5hc2FycmF5KGN0eC50dW5pbmdfbWFzaywgYm9vbCkKICAgIFggPSBucC5hc2FycmF5KGN0eC50cmFuc3BsYW50X2FsbCgpLCBmbG9hdCkKICAgIFggPSBucC5jbGlwKFgsIGxiICsgMWUtNiAqIHNwYW4sIHViIC0gMWUtNiAqIHNwYW4pCiAgICBaID0gbnAubmFuX3RvX251bShucC5jbGlwKG5wLmFzYXJyYXkoY3R4LnRvX3ooWCksIGZsb2F0KSwgLTE0LCAxNCkpCiAgICBpZiBaLnNoYXBlWzBdID4gMTAyNDoKICAgICAgICBaID0gWltjdHgucm5nLmNob2ljZShaLnNoYXBlWzBdLCAxMDI0LCByZXBsYWNlPUZhbHNlKV0KCiAgICBkZWYgcGFkKEEpOgogICAgICAgIHIgPSAoLUEuc2hhcGVbMF0pICUgNjQKICAgICAgICByZXR1cm4gbnAuY29uY2F0ZW5hdGUoW0EsIEFbY3R4LnJuZy5pbnRlZ2VycygwLCBBLnNoYXBlWzBdLCByKV1dLCAwKSBpZiByIGVsc2UgQQogICAgWiA9IHBhZChaKQogICAgcGhhc2VfZW5kID0gY3R4LmVsYXBzZWQoKSArIGN0eC5yZW1haW5pbmcoKQoKICAgIGRlZiBjbGVhbihmLCBnKToKICAgICAgICByZXR1cm4gKG5wLm5hbl90b19udW0obnAuYXNhcnJheShmLCBmbG9hdCksIG5hbj0xZTMsIHBvc2luZj0xZTMsIG5lZ2luZj0xZTMpLAogICAgICAgICAgICAgICAgbnAubmFuX3RvX251bShucC5hc2FycmF5KGcsIGZsb2F0KSkpCgogICAgZGVmIGV2KHosIGZpZCk6CiAgICAgICAgaWYgZmlkIDwgNTA6CiAgICAgICAgICAgIHJldHVybiBjbGVhbigqY3R4LmV2YWxfel9sb3dmaSh6LCBmaWQpKQogICAgICAgIGlmIGN0eC5sb3dmaV9yZWFkeSgpOgogICAgICAgICAgICByZXR1cm4gY2xlYW4oKmN0eC5ldmFsX3ooeikpCiAgICAgICAgZnMsIGdzID0gW10sIFtdCiAgICAgICAgZm9yIGkgaW4gcmFuZ2UoMCwgei5zaGFwZVswXSwgNjMpOiAgIyA2My1yb3cgY2FsbHMgKG5vdCA2NDogdGhlIGhhbmQtb3ZlciB0cmFja2VyIGluZGV4ZXMgNjQtcm93IGNhbGxzKQogICAgICAgICAgICBmLCBnID0gY3R4LmV2YWxfeih6W2k6aSArIDYzXSkKICAgICAgICAgICAgZnMuYXBwZW5kKGYpOyBncy5hcHBlbmQoZykKICAgICAgICAgICAgaWYgbm90IGN0eC5sb3dmaV9yZWFkeSgpOgogICAgICAgICAgICAgICAgdGltZS5zbGVlcChZSUVMRF9TKQogICAgICAgIHJldHVybiBjbGVhbihucC5jb25jYXRlbmF0ZShmcyksIG5wLmNvbmNhdGVuYXRlKGdzLCAwKSkKCiAgICAjIC0tLSBiYWNrZ3JvdW5kIGNvbXBpbGUgb2YgdGhlIGxvdy1maSBlbmdpbmUgKHRocmVhZCBwcm92aWRlZCBieSB0aGUgcnVubmVyLCBjMV9iZ2NfcnVubmVyLnB5KSAtLS0KICAgIGN0eC5sb3dmaV9jb21waWxlX2FzeW5jKFpbOjY0XSwgRklEKQoKICAgICMgLS0tIGZ1bGwtZmlkZWxpdHkgaGVhZCAoZmZyYWNlKSB3aGlsZSBjb21waWxpbmcgLS0tCiAgICBkZWYgZnJvemVuX3JhY2Uoeiwgc3RlcHMsIGZpZCwgbHIpOgogICAgICAgIG0gPSBucC56ZXJvc19saWtlKHopOyB2ID0gbnAuemVyb3NfbGlrZSh6KQogICAgICAgIGJlc3QgPSBucC5mdWxsKHouc2hhcGVbMF0sIG5wLmluZikKICAgICAgICBmb3IgcyBpbiByYW5nZSgxLCBzdGVwcyArIDEpOgogICAgICAgICAgICBmLCBnID0gZXYoeiwgZmlkKQogICAgICAgICAgICBiZXN0ID0gbnAubWluaW11bShiZXN0LCBmKQogICAgICAgICAgICBnID0gZy5jb3B5KCk7IGdbOiwgdG1dID0gMC4wCiAgICAgICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgICAgICB6ID0gbnAuY2xpcCh6IC0gbHIgKiBkLCAtMTQsIDE0KQogICAgICAgICAgICBpZiBjdHgucmVtYWluaW5nKCkgPCAyOgogICAgICAgICAgICAgICAgYnJlYWsKICAgICAgICByZXR1cm4geiwgYmVzdAoKICAgIGhlYWQgPSBaCiAgICBmb3Igc3RlcHMsIGtlZXAgaW4gSEVBRF9SVU5HUzoKICAgICAgICB6LCBiZXN0ID0gZnJvemVuX3JhY2UoaGVhZCwgc3RlcHMsIDUwLCAwLjEpCiAgICAgICAgbyA9IG5wLmFyZ3NvcnQoYmVzdClbOmtlZXBdCiAgICAgICAgaGVhZCwgaGVhZF9mID0geltvXSwgYmVzdFtvXQogICAgICAgIGN0eC5sb2coImJnYyBoZWFkIHJ1bmciLCBoZWFkLnNoYXBlWzBdLCBmbG9hdChucC5taW4oYmVzdCkpLCAiY29tcGlsZWQiIGlmIGN0eC5sb3dmaV9yZWFkeSgpIGVsc2UgImNvbXBpbGluZyIpCiAgICBobSA9IG5wLnplcm9zX2xpa2UoaGVhZCk7IGh2ID0gbnAuemVyb3NfbGlrZShoZWFkKQogICAgaHMgPSAwCiAgICB3aGlsZSBub3QgY3R4Lmxvd2ZpX3JlYWR5KCkgYW5kIGN0eC5lbGFwc2VkKCkgPCBIRUFEX01BWCAqIHBoYXNlX2VuZDoKICAgICAgICBocyArPSAxCiAgICAgICAgZiwgZyA9IGV2KGhlYWQsIDUwKQogICAgICAgIGhlYWRfZiA9IG5wLm1pbmltdW0oaGVhZF9mLCBmKQogICAgICAgIGhtLCBodiwgZCA9IGN0eC5hZGFtKGhtLCBodiwgZywgaHMpCiAgICAgICAgc3RlcCA9IDAuMSAqIGQKICAgICAgICBzdGVwWzosIHRtXSAqPSAwLjMKICAgICAgICBoZWFkID0gbnAuY2xpcChoZWFkIC0gc3RlcCwgLTE0LCAxNCkKICAgIHdoaWxlIG5vdCBjdHgubG93ZmlfcmVhZHkoKSBhbmQgY3R4LnJlbWFpbmluZygpID4gMjoKICAgICAgICB0aW1lLnNsZWVwKDAuNSkKICAgIHRfYywgZXJyID0gY3R4Lmxvd2ZpX2NvbXBpbGVfd2FpdCgpCiAgICBjdHgubG9nKCJiZ2MgbG93ZmkgY29tcGlsZWQgYXQiLCB0X2MsICJlcnIiLCBlcnIsICJoZWFkIHBvbGlzaCBzdGVwcyIsIGhzLAogICAgICAgICAgICAiaGVhZCBiZXN0IiwgZmxvYXQobnAubWluKGhlYWRfZikpKQoKICAgICMgLS0tIEJBU0UncyBsb3ctZmkgaGFsdmluZyByYWNlIG9uIGFsbCBzdGFydHMsIHN3aXRjaCBhdCAxMjggLS0tCiAgICB0X2xhdGVzdCA9IFNXSVRDSF9MQVRFU1QgKiBwaGFzZV9lbmQKICAgIHBvb2wgPSBaCiAgICB3aGlsZSBwb29sLnNoYXBlWzBdID4gMTI4IGFuZCBjdHguZWxhcHNlZCgpIDwgdF9sYXRlc3Q6CiAgICAgICAgeiwgYmVzdCA9IGZyb3plbl9yYWNlKHBvb2wsIDUwLCBGSUQsIDAuMSkKICAgICAgICBvID0gbnAuYXJnc29ydChiZXN0KVs6bWF4KDEyOCwgcG9vbC5zaGFwZVswXSAvLyAyKV0KICAgICAgICBwb29sID0geltvXQogICAgICAgIGN0eC5sb2coImJnYyBydW5nIiwgcG9vbC5zaGFwZVswXSwgZmxvYXQobnAubWluKGJlc3QpKSkKICAgIHBvb2wgPSBwYWQocG9vbCkKCiAgICAjIC0tLSBmdWxsIGZpZGVsaXR5OiByZS1yYW5rIHJhY2Ugc3Vydml2b3JzLCBtZXJnZSBoZWFkIHJvd3MsIEJBU0UncyBkZXNjZW50IC0tLQogICAgZiwgXyA9IGV2KHBvb2wsIDUwKQogICAgcmFjZV90b3AgPSBwb29sW25wLmFyZ3NvcnQoZilbOk5fUkFDRV1dCiAgICBoZWFkX3RvcCA9IGhlYWRbbnAuYXJnc29ydChoZWFkX2YpWzpOX0hFQURdXQogICAgcG9vbCA9IG5wLmNvbmNhdGVuYXRlKFtyYWNlX3RvcCwgaGVhZF90b3BdLCAwKQogICAgY3R4LmxvZygiYmdjIHN3aXRjaCIsIGZsb2F0KG5wLm1pbihmKSksIGZsb2F0KG5wLm1pbihoZWFkX2YpKSkKICAgIG0gPSBucC56ZXJvc19saWtlKHBvb2wpOyB2ID0gbnAuemVyb3NfbGlrZShwb29sKQogICAgdHN0YXJ0ID0gY3R4LmVsYXBzZWQoKQogICAgZHVyID0gbWF4KGN0eC5yZW1haW5pbmcoKSwgMS4wKQogICAgcyA9IDAKICAgIHdoaWxlIFRydWU6CiAgICAgICAgcyArPSAxCiAgICAgICAgZiwgZyA9IGV2KHBvb2wsIDUwKQogICAgICAgIGZyYWMgPSBtaW4oKGN0eC5lbGFwc2VkKCkgLSB0c3RhcnQpIC8gZHVyLCAxLjApCiAgICAgICAgbHIgPSAwLjEyICogKDEgLSBmcmFjKSArIDAuMDE1CiAgICAgICAgbSwgdiwgZCA9IGN0eC5hZGFtKG0sIHYsIGcsIHMpCiAgICAgICAgc3RlcCA9IGxyICogZAogICAgICAgIHN0ZXBbOiwgdG1dICo9IDAuMwogICAgICAgIHBvb2wgPSBucC5jbGlwKHBvb2wgLSBzdGVwLCAtMTQsIDE0KQo=").decode()


def add_async(RaceContext):
    def lowfi_compile_async(self, Z, nfreq):
        st = self.bgc_state = dict(done=False, t=None, err=None)

        def work():
            try:
                self.eval_z_lowfi(Z, nfreq)
            except BaseException as e:  # BudgetExhausted or a build error; the module then compiles in line
                st["err"] = repr(e)[:300]
            st["t"] = round(self.elapsed(), 2)
            st["done"] = True

        self.bgc_thread = threading.Thread(target=work, name="bgc-lowfi-compile", daemon=True)
        self.bgc_thread.start()

    def lowfi_ready(self):
        st = getattr(self, "bgc_state", None)
        return True if st is None else bool(st["done"])

    def lowfi_compile_wait(self):
        th = getattr(self, "bgc_thread", None)
        if th is not None:
            th.join()
        st = getattr(self, "bgc_state", None) or {}
        return st.get("t"), st.get("err")

    RaceContext.lowfi_compile_async = lowfi_compile_async
    RaceContext.lowfi_ready = lowfi_ready
    RaceContext.lowfi_compile_wait = lowfi_compile_wait


def main():
    argv = sys.argv[1:]
    src = os.environ["LAB_SRC"]
    out = argv[argv.index("--out") + 1]
    m = Path(out.rstrip("/") + ".bgc") / "bgc.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(METHOD_CODE)
    ct1 = os.environ.get("HX5_CT1_DIR", os.path.join(src, "ct1"))
    sys.path.insert(0, ct1)
    import global_phase
    add_async(global_phase.RaceContext)
    print(f"c1_bgc_runner: method {m}; RaceContext gains lowfi_compile_async/ready/wait", flush=True)
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", "0.40", "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner
    hx5_runner.main()


if __name__ == "__main__":
    main()

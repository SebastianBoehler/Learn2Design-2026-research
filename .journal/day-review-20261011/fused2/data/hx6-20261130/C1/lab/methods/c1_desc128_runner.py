#!/usr/bin/env python3
"""C1 runner for desc128 (runner kind): BASE's pipeline (hx5_runner, CT1 global policy, S2fTX tail) with
--global-frac 0.55 instead of 0.40 and racing module hx6-lab/methods/desc128.py (embedded below). The bgc thread
helpers stay attached to RaceContext but desc128 does not use them. Everything else is BASE's runner.

    python c1_desc128_runner.py <CT1/S2fTX flags>     (LAB_SRC = deployed src/ root)
"""
import base64
import os
import sys
import threading
from pathlib import Path

GLOBAL_FRAC = "0.55"
METHOD_CODE = base64.b64decode("IiIiQzEgUjQgZGVzYzEyOCAocnVuIGJ5IGMxX2Rlc2MxMjhfcnVubmVyLnB5IHdpdGggLS1nbG9iYWwtZnJhYyAwLjU1LCBzbyB0aGUgcGhhc2UgZW5kcyBhdCA2NjAgcyBvZiAxLDIwMCk6IGkwMDIncwpyYWNlIGFuZCBzd2l0Y2ggYXQgMTI4LCBidXQgYWxsIDEyOCBzdXJ2aXZvcnMgZGVzY2VuZCBhdCBmdWxsIGZpZGVsaXR5IHVudGlsIFRfQ1VUIG9mIHRoZSBwaGFzZSAoNDgwIHMpLCB0aGVuIHRoZSA2NApiZXN0IGJ5IGZ1bGwtZmkgdmFsdWUgc28gZmFyIGNvbnRpbnVlIHRvIHRoZSBoYW5kLW92ZXIgYXQgNjYwIHMuIFRoZSBoYW5kLW92ZXIvY29tbWl0IGJhc2luIGlzIGNob3NlbiBhZnRlciB+MjcwIHMgb2YKZnVsbC1maSBkZXNjZW50IGluc3RlYWQgb2YgfjY1IHMuCgpQYXJlbnQgaTAwMiAoc3cxMjgpOiBCQVNFJ3MgcmFjZSBzd2l0Y2hpbmcgdG8gZnVsbCBmaWRlbGl0eSBhdCAxMjggKGkwMDEncyBsZXZlciwgd2l0aG91dCBpdHMgaGVhZCksIHRoZW4gYSBmdWxsLWZpZGVsaXR5CnNlbGVjdGlvbiBydW5nOiBhbGwgMTI4IHJhY2Ugc3Vydml2b3JzIGRlc2NlbmQgYXQgZnVsbCBmaWRlbGl0eSAodHVuaW5ncyBmcmVlLCBCQVNFJ3MgZGVzY2VudCkgZm9yIGEgcXVhcnRlciBvZiB0aGUKcmVtYWluaW5nIHBoYXNlLCBhbmQgdGhlIDY0IHdpdGggdGhlIGJlc3QgZnVsbC1maWRlbGl0eSB2YWx1ZSBzbyBmYXIgY29udGludWUgdG8gdGhlIGhhbmQtb3Zlci4KCmkwMDEgKGIwMDYpOiB0aGUgMzAwLXMgZ2FpbiBjYW1lIGZyb20gdGhlIGVhcmxpZXIgc3dpdGNoOyBpdHMgZnVsbC1maSBoZWFkIG5ldmVyIGJlYXQgdGhlIHJhY2Ugc3Vydml2b3JzIGFuZCBkZWxheWVkCnRoZSByYWNlIH4yMCBzLiBCQVNFIHBpY2tzIGl0cyBmaW5hbCA2NCBmcm9tIG9uZSBmdWxsLWZpIGV2YWx1YXRpb24gb2YgMTI4IHJvd3Mgd2hvc2UgdHVuaW5ncyB3ZXJlIGZyb3plbiBkdXJpbmcgdGhlCmxvdy1maSByYWNlLCBzbyB0aGUgaGFuZC1vdmVyIGJhc2luIGlzIGRlY2lkZWQgYmVmb3JlIGFueSBmdWxsLWZpIGRlc2NlbnQuIFJhY2luZyAxMjggYXQgZnVsbCBmaWRlbGl0eSBmaXJzdCBsZXRzCnRoZSBjdXQgc2VlIHdoaWNoIGJhc2lucyBkZXNjZW5kLCBub3Qgd2hlcmUgdGhleSBzdGFydC4KIiIiCmltcG9ydCBudW1weSBhcyBucAoKRklEID0gMTAKVF9DVVQgPSA0ODAuMCAvIDY2MC4wICAjIG9mIHRoZSBwaGFzZTogZW5kIG9mIHRoZSAxMjgtcm93IGZ1bGwtZmkgZGVzY2VudAoKCmRlZiBzZWFyY2goY3R4KToKICAgIGxiID0gbnAuYXNhcnJheShjdHgubGIsIGZsb2F0KTsgdWIgPSBucC5hc2FycmF5KGN0eC51YiwgZmxvYXQpCiAgICBzcGFuID0gdWIgLSBsYgogICAgdG0gPSBucC5hc2FycmF5KGN0eC50dW5pbmdfbWFzaywgYm9vbCkKICAgIFggPSBucC5hc2FycmF5KGN0eC50cmFuc3BsYW50X2FsbCgpLCBmbG9hdCkKICAgIFggPSBucC5jbGlwKFgsIGxiICsgMWUtNiAqIHNwYW4sIHViIC0gMWUtNiAqIHNwYW4pCiAgICBaID0gbnAubmFuX3RvX251bShucC5jbGlwKG5wLmFzYXJyYXkoY3R4LnRvX3ooWCksIGZsb2F0KSwgLTE0LCAxNCkpCiAgICBpZiBaLnNoYXBlWzBdID4gMTAyNDoKICAgICAgICBaID0gWltjdHgucm5nLmNob2ljZShaLnNoYXBlWzBdLCAxMDI0LCByZXBsYWNlPUZhbHNlKV0KCiAgICBkZWYgcGFkKEEpOgogICAgICAgIHIgPSAoLUEuc2hhcGVbMF0pICUgNjQKICAgICAgICByZXR1cm4gbnAuY29uY2F0ZW5hdGUoW0EsIEFbY3R4LnJuZy5pbnRlZ2VycygwLCBBLnNoYXBlWzBdLCByKV1dLCAwKSBpZiByIGVsc2UgQQogICAgWiA9IHBhZChaKQoKICAgIGRlZiBldih6LCBmaWQpOgogICAgICAgIGYsIGcgPSBjdHguZXZhbF96KHopIGlmIGZpZCA+PSA1MCBlbHNlIGN0eC5ldmFsX3pfbG93ZmkoeiwgZmlkKQogICAgICAgIHJldHVybiAobnAubmFuX3RvX251bShucC5hc2FycmF5KGYsIGZsb2F0KSwgbmFuPTFlMywgcG9zaW5mPTFlMywgbmVnaW5mPTFlMyksCiAgICAgICAgICAgICAgICBucC5uYW5fdG9fbnVtKG5wLmFzYXJyYXkoZywgZmxvYXQpKSkKCiAgICBkZWYgZnJvemVuX3JhY2Uoeiwgc3RlcHMsIGxyKToKICAgICAgICBtID0gbnAuemVyb3NfbGlrZSh6KTsgdiA9IG5wLnplcm9zX2xpa2UoeikKICAgICAgICBiZXN0ID0gbnAuZnVsbCh6LnNoYXBlWzBdLCBucC5pbmYpCiAgICAgICAgZm9yIHMgaW4gcmFuZ2UoMSwgc3RlcHMgKyAxKToKICAgICAgICAgICAgZiwgZyA9IGV2KHosIEZJRCkKICAgICAgICAgICAgYmVzdCA9IG5wLm1pbmltdW0oYmVzdCwgZikKICAgICAgICAgICAgZyA9IGcuY29weSgpOyBnWzosIHRtXSA9IDAuMAogICAgICAgICAgICBtLCB2LCBkID0gY3R4LmFkYW0obSwgdiwgZywgcykKICAgICAgICAgICAgeiA9IG5wLmNsaXAoeiAtIGxyICogZCwgLTE0LCAxNCkKICAgICAgICAgICAgaWYgY3R4LnJlbWFpbmluZygpIDwgMjoKICAgICAgICAgICAgICAgIGJyZWFrCiAgICAgICAgcmV0dXJuIHosIGJlc3QKCiAgICBwaGFzZV9lbmQgPSBjdHguZWxhcHNlZCgpICsgY3R4LnJlbWFpbmluZygpCiAgICBwb29sID0gWgogICAgaWYgY3R4LnJlbWFpbmluZygpID4gMzMwOgogICAgICAgIGV2KFpbOjY0XSwgRklEKSAgIyBidWlsZHMgdGhlIGxvdy1maSBlbmdpbmUgKGFzIEJBU0UpCiAgICAgICAgdF9sYXRlc3QgPSAwLjYyICogcGhhc2VfZW5kCiAgICAgICAgd2hpbGUgcG9vbC5zaGFwZVswXSA+IDEyOCBhbmQgY3R4LmVsYXBzZWQoKSA8IHRfbGF0ZXN0OgogICAgICAgICAgICB6LCBiZXN0ID0gZnJvemVuX3JhY2UocG9vbCwgNTAsIDAuMSkKICAgICAgICAgICAgcG9vbCA9IHpbbnAuYXJnc29ydChiZXN0KVs6bWF4KDEyOCwgcG9vbC5zaGFwZVswXSAvLyAyKV1dCiAgICAgICAgICAgIGN0eC5sb2coInN3MTI4IHJ1bmciLCBwb29sLnNoYXBlWzBdLCBmbG9hdChucC5taW4oYmVzdCkpKQogICAgICAgIHBvb2wgPSBwYWQocG9vbCkKICAgIGVsc2U6CiAgICAgICAgcG9vbCA9IFpbOjEyOF0KCiAgICAjIGZ1bGwgZmlkZWxpdHk6IEJBU0UncyBkZXNjZW50IHNjaGVkdWxlIG92ZXIgdGhlIHdob2xlIHJlbWFpbmluZyBwaGFzZTsgc2VsZWN0aW9uIHJ1bmcgb24gMTI4IGZpcnN0CiAgICB0c3RhcnQgPSBjdHguZWxhcHNlZCgpCiAgICBkdXIgPSBtYXgoY3R4LnJlbWFpbmluZygpLCAxLjApCiAgICB0X2N1dCA9IFRfQ1VUICogcGhhc2VfZW5kCiAgICBtID0gbnAuemVyb3NfbGlrZShwb29sKTsgdiA9IG5wLnplcm9zX2xpa2UocG9vbCkKICAgIGJlc3QgPSBucC5mdWxsKHBvb2wuc2hhcGVbMF0sIG5wLmluZikKICAgIHMgPSAwCiAgICBjdXQgPSBwb29sLnNoYXBlWzBdIDw9IDY0CiAgICB3aGlsZSBUcnVlOgogICAgICAgIHMgKz0gMQogICAgICAgIGYsIGcgPSBldihwb29sLCA1MCkKICAgICAgICBiZXN0ID0gbnAubWluaW11bShiZXN0LCBmKQogICAgICAgIGlmIG5vdCBjdXQgYW5kIGN0eC5lbGFwc2VkKCkgPj0gdF9jdXQ6CiAgICAgICAgICAgIG8gPSBucC5hcmdzb3J0KGJlc3QpWzo2NF0KICAgICAgICAgICAgcG9vbCwgbSwgdiwgYmVzdCwgZiwgZyA9IHBvb2xbb10sIG1bb10sIHZbb10sIGJlc3Rbb10sIGZbb10sIGdbb10KICAgICAgICAgICAgY3V0ID0gVHJ1ZQogICAgICAgICAgICBjdHgubG9nKCJzdzEyOCBjdXQiLCBzLCBmbG9hdChiZXN0WzBdKSwgZmxvYXQoYmVzdFstMV0pKQogICAgICAgIGZyYWMgPSBtaW4oKGN0eC5lbGFwc2VkKCkgLSB0c3RhcnQpIC8gZHVyLCAxLjApCiAgICAgICAgbHIgPSAwLjEyICogKDEgLSBmcmFjKSArIDAuMDE1CiAgICAgICAgbSwgdiwgZCA9IGN0eC5hZGFtKG0sIHYsIGcsIHMpCiAgICAgICAgc3RlcCA9IGxyICogZAogICAgICAgIHN0ZXBbOiwgdG1dICo9IDAuMwogICAgICAgIHBvb2wgPSBucC5jbGlwKHBvb2wgLSBzdGVwLCAtMTQsIDE0KQo=").decode()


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
    m = Path(out.rstrip("/") + ".desc128") / "desc128.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(METHOD_CODE)
    ct1 = os.environ.get("HX5_CT1_DIR", os.path.join(src, "ct1"))
    sys.path.insert(0, ct1)
    import global_phase
    add_async(global_phase.RaceContext)
    print(f"c1_desc128_runner: global-frac {GLOBAL_FRAC}; method {m}; RaceContext gains lowfi_compile_async/ready/wait", flush=True)
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", GLOBAL_FRAC, "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner
    hx5_runner.main()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""C1 runner for ffrace2 (runner kind): the 8-lineage-tail runner with global-frac 0.42 (hand-over at 504 s) and racing
module ffrace2 (annealed full-fi read-out head to 300 s with a background low-fi compile, then the low-fi race),
embedded below; ffrace2 uses the runner's lowfi_compile_async/ready/wait.

C1 runner for ffanneal: i006's runner (8-lineage tail) with global-frac 0.25 (hand-over at 300 s) and
racing module ffanneal (full-fidelity frame, annealed to the phase end). Earlier runner text follows.

C1 runner for earlywide: i005 (tailwide) with the hand-over at global-frac 0.27 (324 s of 1,200)
instead of 0.40, racing module sw128e (sw128 adjusted to the shorter phase).

C1 runner for tailwide (runner kind): i002 (sw128, embedded below; global-frac 0.40 as BASE) plus a wider
S2fTX tail. BASE commits R = 4 lineages at 0.40; in BASE and i002 logs the commit leader is the final winner on only
~20/36 runs, and rows 0.1-0.3 behind at commit often overtake. Here the commit takes up to 2R = 8 distinct locked
lineages, which descend on the 2R-row fused kernel (compiled in warmup) until prog WIDE_CUT_PROG = 0.62; the R best
then continue in S2fTX's own fused loop (solo fork at 0.75 unchanged). Everything else is BASE's runner.

    python c1_tailwide_runner.py <CT1/S2fTX flags>     (LAB_SRC = deployed src/ root)
"""
import base64
import os
import sys
import threading
from pathlib import Path

GLOBAL_FRAC = "0.42"
METHOD_CODE = base64.b64decode("IiIiQzEgUjggZmZyYWNlMiAocnVuIGJ5IGMxX2ZmcmFjZTJfcnVubmVyLnB5LCBnbG9iYWwtZnJhYyAwLjQyOiBwaGFzZSBlbmRzIGF0IDUwNCBzIG9mIDEsMjAwOyA4LWxpbmVhZ2UgdGFpbCkuCgowLTMwMCBzOiBpMDA3J3MgcmVhZC1vdXQgZnJhbWU6IGZmcmFjZSBydW5ncyAoMTAyNCB4IDYgZnJvemVuIGZ1bGwtZmkgc3RlcHMgLT4gMjU2IHggMjAgLT4gNjMgcm93cykgYW5kIGEgNjMtcm93CmZ1bGwtZmkgZGVzY2VudCBhbm5lYWxlZCB0byBpdHMgbHIgZmxvb3IgYXQgMzAwIHMuIE1lYW53aGlsZSB0aGUgcnVubmVyJ3MgYmFja2dyb3VuZCB0aHJlYWQgY29tcGlsZXMgdGhlIDEwLWZyZXEKZW5naW5lOyB3aGlsZSBpdCBjb21waWxlcywgdGhlIG1haW4gdGhyZWFkIHNsZWVwcyBZSUVMRF9TIGFmdGVyIGV2ZXJ5IDYzLXJvdyBjYWxsICh0aGUgR1BVIGNhbGwgaG9sZHMgdGhlIEdJTCkuCjMwMCBzIG9uOiBCQVNFJ3MgbG93LWZpIGhhbHZpbmcgcmFjZSBvbiBhbGwgMTAyNCBzdGFydHMgKDUwIGZyb3plbiBzdGVwcyBwZXIgcnVuZywgdG8gMTI4KSwgZnVsbC1maSByZS1yYW5rLCB0aGVuIGEKNjQtcm93IHBvb2wgb2YgdGhlIDMyIGJlc3QgcmFjZSBzdXJ2aXZvcnMgYW5kIHRoZSAzMiBiZXN0IGFubmVhbGVkIHJvd3MgZGVzY2VuZHMgdW50aWwgdGhlIGhhbmQtb3Zlci4gNjMtcm93IGNhbGxzCmJlZm9yZSB0aGUgZmluYWwgcG9vbCBrZWVwIHRoZSBoYW5kLW92ZXIgdHJhY2tlciAoNjQtcm93IGNhbGxzKSBvbiB0aGUgZmluYWwgcG9vbCBvbmx5LgppMDA3IGhhZCB0aGUgYmVzdCAzMDAtcyB2YWx1ZSBidXQgYSB3aWRlciAxMjAwLXMgc3ByZWFkIHdpdGhvdXQgcmFjZSBzZWxlY3Rpb247IHRoaXMgcmVzdG9yZXMgdGhlIHJhY2UgZm9yIHRoZSB0YWlsLgoiIiIKaW1wb3J0IHRpbWUKCmltcG9ydCBudW1weSBhcyBucAoKRklEID0gMTAKVF9SRUFEID0gMzAwLjAgICMgczogdGhlIHJlYWQtb3V0IHRoZSBoZWFkIGFubmVhbHMgdG8KWUlFTERfUyA9IDAuMQpSVU5HUyA9ICgoNiwgMjU2KSwgKDIwLCA2MykpCk5fUkFDRSwgTl9IRUFEID0gMzIsIDMyCgoKZGVmIHNlYXJjaChjdHgpOgogICAgbGIgPSBucC5hc2FycmF5KGN0eC5sYiwgZmxvYXQpOyB1YiA9IG5wLmFzYXJyYXkoY3R4LnViLCBmbG9hdCkKICAgIHNwYW4gPSB1YiAtIGxiCiAgICB0bSA9IG5wLmFzYXJyYXkoY3R4LnR1bmluZ19tYXNrLCBib29sKQogICAgWCA9IG5wLmFzYXJyYXkoY3R4LnRyYW5zcGxhbnRfYWxsKCksIGZsb2F0KQogICAgWCA9IG5wLmNsaXAoWCwgbGIgKyAxZS02ICogc3BhbiwgdWIgLSAxZS02ICogc3BhbikKICAgIFogPSBucC5uYW5fdG9fbnVtKG5wLmNsaXAobnAuYXNhcnJheShjdHgudG9feihYKSwgZmxvYXQpLCAtMTQsIDE0KSkKICAgIGlmIFouc2hhcGVbMF0gPiAxMDI0OgogICAgICAgIFogPSBaW2N0eC5ybmcuY2hvaWNlKFouc2hhcGVbMF0sIDEwMjQsIHJlcGxhY2U9RmFsc2UpXQoKICAgIGRlZiBwYWQoQSk6CiAgICAgICAgciA9ICgtQS5zaGFwZVswXSkgJSA2NAogICAgICAgIHJldHVybiBucC5jb25jYXRlbmF0ZShbQSwgQVtjdHgucm5nLmludGVnZXJzKDAsIEEuc2hhcGVbMF0sIHIpXV0sIDApIGlmIHIgZWxzZSBBCiAgICBaID0gcGFkKFopCiAgICBwaGFzZV9lbmQgPSBjdHguZWxhcHNlZCgpICsgY3R4LnJlbWFpbmluZygpCiAgICB0X3JlYWQgPSBtaW4oVF9SRUFELCBwaGFzZV9lbmQgLSAxLjApCiAgICBjdHgubG93ZmlfY29tcGlsZV9hc3luYyhaWzo2NF0sIEZJRCkKCiAgICBkZWYgY2xlYW4oZiwgZyk6CiAgICAgICAgcmV0dXJuIChucC5uYW5fdG9fbnVtKG5wLmFzYXJyYXkoZiwgZmxvYXQpLCBuYW49MWUzLCBwb3NpbmY9MWUzLCBuZWdpbmY9MWUzKSwKICAgICAgICAgICAgICAgIG5wLm5hbl90b19udW0obnAuYXNhcnJheShnLCBmbG9hdCkpKQoKICAgIGRlZiBldih6LCBmaWQ9NTApOgogICAgICAgIGlmIGZpZCA8IDUwOgogICAgICAgICAgICByZXR1cm4gY2xlYW4oKmN0eC5ldmFsX3pfbG93ZmkoeiwgZmlkKSkKICAgICAgICBmcywgZ3MgPSBbXSwgW10KICAgICAgICBmb3IgaSBpbiByYW5nZSgwLCB6LnNoYXBlWzBdLCA2Myk6ICAjIDYzLXJvdyBjYWxsczogbm90IHRyYWNrZWQgcGVyIGluZGV4LCBhbmQgYSBHSUwgZ2FwIGZvciB0aGUgY29tcGlsZQogICAgICAgICAgICBmLCBnID0gY3R4LmV2YWxfeih6W2k6aSArIDYzXSkKICAgICAgICAgICAgZnMuYXBwZW5kKGYpOyBncy5hcHBlbmQoZykKICAgICAgICAgICAgaWYgbm90IGN0eC5sb3dmaV9yZWFkeSgpOgogICAgICAgICAgICAgICAgdGltZS5zbGVlcChZSUVMRF9TKQogICAgICAgIHJldHVybiBjbGVhbihucC5jb25jYXRlbmF0ZShmcyksIG5wLmNvbmNhdGVuYXRlKGdzLCAwKSkKCiAgICBkZWYgZnJvemVuKHosIHN0ZXBzLCBmaWQsIGxyKToKICAgICAgICBtID0gbnAuemVyb3NfbGlrZSh6KTsgdiA9IG5wLnplcm9zX2xpa2UoeikKICAgICAgICBiZXN0ID0gbnAuZnVsbCh6LnNoYXBlWzBdLCBucC5pbmYpCiAgICAgICAgZm9yIHMgaW4gcmFuZ2UoMSwgc3RlcHMgKyAxKToKICAgICAgICAgICAgZiwgZyA9IGV2KHosIGZpZCkKICAgICAgICAgICAgYmVzdCA9IG5wLm1pbmltdW0oYmVzdCwgZikKICAgICAgICAgICAgZyA9IGcuY29weSgpOyBnWzosIHRtXSA9IDAuMAogICAgICAgICAgICBtLCB2LCBkID0gY3R4LmFkYW0obSwgdiwgZywgcykKICAgICAgICAgICAgeiA9IG5wLmNsaXAoeiAtIGxyICogZCwgLTE0LCAxNCkKICAgICAgICByZXR1cm4geiwgYmVzdAoKICAgIGRlZiBkZXNjZW5kKHBvb2wsIHVudGlsLCBmaWRfcm93cz1Ob25lKToKICAgICAgICBtID0gbnAuemVyb3NfbGlrZShwb29sKTsgdiA9IG5wLnplcm9zX2xpa2UocG9vbCkKICAgICAgICBiZXN0ID0gbnAuZnVsbChwb29sLnNoYXBlWzBdLCBucC5pbmYpCiAgICAgICAgdDAgPSBjdHguZWxhcHNlZCgpOyBkdXIgPSBtYXgodW50aWwgLSB0MCAtIDEuMCwgMS4wKQogICAgICAgIHMgPSAwCiAgICAgICAgd2hpbGUgY3R4LmVsYXBzZWQoKSA8IHVudGlsOgogICAgICAgICAgICBzICs9IDEKICAgICAgICAgICAgZiwgZyA9IGV2KHBvb2wpIGlmIGZpZF9yb3dzIGlzIE5vbmUgZWxzZSBjbGVhbigqY3R4LmV2YWxfeihwb29sKSkKICAgICAgICAgICAgYmVzdCA9IG5wLm1pbmltdW0oYmVzdCwgZikKICAgICAgICAgICAgbHIgPSAwLjEyICogKDEgLSBtaW4oKGN0eC5lbGFwc2VkKCkgLSB0MCkgLyBkdXIsIDEuMCkpICsgMC4wMTUKICAgICAgICAgICAgbSwgdiwgZCA9IGN0eC5hZGFtKG0sIHYsIGcsIHMpCiAgICAgICAgICAgIHN0ZXAgPSBsciAqIGQKICAgICAgICAgICAgc3RlcFs6LCB0bV0gKj0gMC4zCiAgICAgICAgICAgIHBvb2wgPSBucC5jbGlwKHBvb2wgLSBzdGVwLCAtMTQsIDE0KQogICAgICAgIHJldHVybiBwb29sLCBiZXN0LCBzCgogICAgIyAtLS0gcmVhZC1vdXQgaGVhZDogZmZyYWNlIHJ1bmdzICsgYW5uZWFsZWQgZGVzY2VudCB0byB0X3JlYWQgLS0tCiAgICBoZWFkID0gWgogICAgZm9yIHN0ZXBzLCBrZWVwIGluIFJVTkdTOgogICAgICAgIHosIGJlc3QgPSBmcm96ZW4oaGVhZCwgc3RlcHMsIDUwLCAwLjEpCiAgICAgICAgaGVhZCA9IHpbbnAuYXJnc29ydChiZXN0KVs6a2VlcF1dCiAgICAgICAgY3R4LmxvZygiZmZyYWNlMiBoZWFkIHJ1bmciLCBoZWFkLnNoYXBlWzBdLCBmbG9hdChucC5taW4oYmVzdCkpLCAicmVhZHkiIGlmIGN0eC5sb3dmaV9yZWFkeSgpIGVsc2UgImNvbXBpbGluZyIpCiAgICBoZWFkLCBoZWFkX2Jlc3QsIGhzID0gZGVzY2VuZChoZWFkLCB0X3JlYWQpCiAgICB3aGlsZSBub3QgY3R4Lmxvd2ZpX3JlYWR5KCkgYW5kIGN0eC5yZW1haW5pbmcoKSA+IDI6CiAgICAgICAgdGltZS5zbGVlcCgwLjUpCiAgICB0X2MsIGVyciA9IGN0eC5sb3dmaV9jb21waWxlX3dhaXQoKQogICAgY3R4LmxvZygiZmZyYWNlMiByZWFkLW91dCIsIGZsb2F0KG5wLm1pbihoZWFkX2Jlc3QpKSwgInN0ZXBzIiwgaHMsICJsb3dmaSBjb21waWxlZCBhdCIsIHRfYywgImVyciIsIGVycikKCiAgICAjIC0tLSBCQVNFJ3MgbG93LWZpIHJhY2Ugb24gYWxsIHN0YXJ0cywgdGhlbiB0aGUgbWVyZ2VkIDY0LXJvdyBwb29sIHRvIHRoZSBoYW5kLW92ZXIgLS0tCiAgICBwb29sID0gWgogICAgd2hpbGUgcG9vbC5zaGFwZVswXSA+IDEyOCBhbmQgY3R4LnJlbWFpbmluZygpID4gOTA6CiAgICAgICAgeiwgYmVzdCA9IGZyb3plbihwb29sLCA1MCwgRklELCAwLjEpCiAgICAgICAgcG9vbCA9IHpbbnAuYXJnc29ydChiZXN0KVs6bWF4KDEyOCwgcG9vbC5zaGFwZVswXSAvLyAyKV1dCiAgICAgICAgY3R4LmxvZygiZmZyYWNlMiBydW5nIiwgcG9vbC5zaGFwZVswXSwgZmxvYXQobnAubWluKGJlc3QpKSkKICAgIHBvb2wgPSBwYWQocG9vbCkKICAgIGYsIF8gPSBldihwb29sKQogICAgcmFjZSA9IHBvb2xbbnAuYXJnc29ydChmKVs6Tl9SQUNFXV0KICAgIGtlZXAgPSBoZWFkW25wLmFyZ3NvcnQoaGVhZF9iZXN0KVs6Tl9IRUFEXV0KICAgIGN0eC5sb2coImZmcmFjZTIgbWVyZ2U6IHJhY2UgYmVzdCIsIGZsb2F0KG5wLm1pbihmKSksICJoZWFkIGJlc3QiLCBmbG9hdChucC5taW4oaGVhZF9iZXN0KSkpCiAgICBmaW5hbCA9IG5wLmNvbmNhdGVuYXRlKFtyYWNlLCBrZWVwXSwgMCkgICMgNjQgcm93czogdGhlIGhhbmQtb3ZlciB0cmFja2VyIGluZGV4ZXMgdGhlc2UgY2FsbHMKICAgIGRlc2NlbmQoZmluYWwsIHBoYXNlX2VuZCwgZmlkX3Jvd3M9VHJ1ZSkgICMgbHIgYW5uZWFscyB0byB0aGUgaGFuZC1vdmVyOyB0aGUgY2xvY2sgZW5kcyB0aGUgcGhhc2UK").decode()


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


# --- tail breadth (C1 R5): commit up to 2R lineages, race them on the 2R kernel to CUT_PROG, keep R, then S2fTX ---
WIDE_CUT_PROG = 0.62


def add_tailwide(CT1):
    import time
    import numpy as np
    import s2ftx as SX
    from fused_kernel import bias_corrections, init_state, pad_rows
    orig_decide, orig_fused = CT1._decide, CT1._fused_loop

    def _decide(self, best, best_z, prog, final):
        r = self.commit_rows_x
        self.commit_rows_x = 2 * r  # commit_rows() picks up to 2R distinct locked lineages
        try:
            return orig_decide(self, best, best_z, prog, final)
        finally:
            self.commit_rows_x = r

    def _fused_loop(self, z, best, best_z):
        obj, R, K = self.obj, self.commit_rows_x, self.k_steps
        n = len(z)
        if n <= R or obj.budget_progress_fraction >= WIDE_CUT_PROG:
            o = np.argsort(best, kind="stable")[:R]
            return orig_fused(self, z[o], best[o], best_z[o])
        if self.fused is None:
            self._build_kernels(obj.value_function_aux(unbounded=True))
        state = pad_rows(init_state(z, best, best_z), 2 * R)  # the 2R kernel is compiled in warmup
        live = np.arange(2 * R) < n
        t, est, steps = 1, None, 0
        max_time = getattr(obj, "_max_time", None)
        self._log(f"tailwide: {n} lineages on the {2 * R}-row kernel until prog {WIDE_CUT_PROG}")
        while not obj.budget_exceeded and obj.budget_progress_fraction < WIDE_CUT_PROG:
            if est is not None and obj.time_left is not None and \
                    obj.time_left < SX.DEADLINE_SAFETY * est + SX.DEADLINE_MARGIN_S:
                break
            prog = obj.budget_progress_fraction
            mid = min(prog + 0.5 * (est or 0.0) / max_time, 1.0) if max_time else prog
            lr = self.main_lr(mid) * live
            before = np.array(state[3])
            t0 = time.perf_counter()
            state = tuple(np.asarray(a) for a in self.fused(state, lr, *bias_corrections(t, K)))
            t, steps = t + K, steps + K
            self.stats["fused_evals"] += K * int(live.sum())
            self.stats["fused_dispatches"] += 1
            state = self._after_dispatch(state, before, live)
            dt = time.perf_counter() - t0
            self.stats["fused_seconds"] += dt
            est = dt if est is None else max(dt, 0.5 * (est + dt))
        self.stats["tailwide_steps"] = steps
        b = np.where(live, np.asarray(state[3]), np.inf)
        o = np.argsort(b, kind="stable")[:R]
        o = o[np.isfinite(b[o])] if np.isfinite(b[o]).any() else o[:1]
        self._log(f"tailwide cut prog {obj.budget_progress_fraction:.3f} after {steps} steps: lineages "
                  f"{np.round(b[:n], 4).tolist()} -> keep {o.tolist()}")
        z2, best2, bz2 = (np.asarray(state[i])[o].copy() for i in (0, 3, 4))
        return orig_fused(self, z2, best2, bz2)

    CT1._decide, CT1._fused_loop = _decide, _fused_loop


def main():
    argv = sys.argv[1:]
    src = os.environ["LAB_SRC"]
    out = argv[argv.index("--out") + 1]
    m = Path(out.rstrip("/") + ".ffrace2") / "ffrace2.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(METHOD_CODE)
    ct1 = os.environ.get("HX5_CT1_DIR", os.path.join(src, "ct1"))
    sys.path.insert(0, ct1)
    import global_phase
    add_async(global_phase.RaceContext)
    import algo
    add_tailwide(algo.CT1)
    print(f"c1_ffrace2_runner: tail 2R to prog {WIDE_CUT_PROG}; global-frac {GLOBAL_FRAC}; method {m}; RaceContext gains lowfi_compile_async/ready/wait", flush=True)
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", GLOBAL_FRAC, "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner
    hx5_runner.main()


if __name__ == "__main__":
    main()

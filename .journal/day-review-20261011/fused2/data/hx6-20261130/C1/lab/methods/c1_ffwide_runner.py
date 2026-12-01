#!/usr/bin/env python3
"""C1 runner for ffwide (runner kind): the ffanneal runner with racing module ffwide (embedded below).

C1 runner for ffanneal (runner kind): i006's runner (8-lineage tail) with global-frac 0.25 (hand-over at 300 s) and
racing module ffanneal (full-fidelity frame, annealed to the phase end), embedded below. Earlier runner text follows.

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

GLOBAL_FRAC = "0.25"
METHOD_CODE = base64.b64decode("IiIiQzEgUjkgZmZ3aWRlOiBmZmFubmVhbCB3aXRoIGEgMTI4LXJvdyBmdWxsLWZpIGRlc2NlbnQ6IHRoZSBhdWRpdGlvbiBrZWVwcyAxMjggcm93cyAobm90IDY0KSwgYWxsIDEyOCBkZXNjZW5kIG9uCnRoZSBhbm5lYWxlZCBzY2hlZHVsZSAoMTI4LXJvdyBjYWxscywgb3V0c2lkZSB0aGUgNjQtcm93IGhhbmQtb3ZlciB0cmFja2VyKSBhbmQgdGhlIDY0IHdpdGggdGhlIGJlc3QgZnVsbC1maSB2YWx1ZQpzbyBmYXIgY29udGludWUgYWZ0ZXIgQ1VUX0ZSQUMgb2YgdGhlIGRlc2NlbnQgdGltZS4gaTAwMiB2cyBpMDAxOiBhIGZ1bGwtZmkgZGVzY2VudCBvZiAxMjggYmVmb3JlIHRoZSBjdXQgcGlja2VkCmJldHRlciBoYW5kLW92ZXIgYmFzaW5zICgtMC4wMjcgYXQgMTIwMCBzLCBwYWlyZWQpLgoKUGFyZW50OiBDMSBSNyBmZmFubmVhbCAocnVuIGJ5IGMxX2ZmYW5uZWFsX3J1bm5lci5weSwgZ2xvYmFsLWZyYWMgMC4yNTogdGhlIHBoYXNlIGVuZHMgYXQgMzAwIHMgb2YgMSwyMDApOiBmZnJhY2UncwpmdWxsLWZpZGVsaXR5IGZyYW1lIChubyBsb3ctZmkgZW5naW5lOiAxMDI0IHN0YXJ0cyB4IDYgZnJvemVuIHN0ZXBzIC0+IDI1NiB4IDIwIC0+IDY0KSwgdGhlbiBCQVNFJ3MgNjQtcm93IGRlc2NlbnQKd2l0aCBpdHMgbHIgYW5uZWFsZWQgZnJvbSAwLjEyIHRvIDAuMDE1IGJ5IHRoZSBlbmQgb2YgdGhlIHBoYXNlLCBzbyB0aGUgMzAwLXMgcmVhZC1vdXQgc2VlcyBmdWxseSBhbm5lYWxlZCByb3dzOwp0aGVuIGkwMDYncyA4LWxpbmVhZ2UgUzJmVFggdGFpbCBmb3IgOTAwIHMuCgpFdmlkZW5jZTogbWFpbi1sYWIgZmZyYWNlIChpMDIxKSB3YXMgfjAuMTM1IGRlZXBlciB0aGFuIEJBU0UgYXQgMzAwIHMgYW5kIH4wLjA1IHNoYWxsb3dlciBhdCAxLDIwMCBzIHdpdGggQkFTRSdzCjQtcm93IHRhaWw7IEMxIGkwMDYgc2hvd2VkIGFubmVhbGluZyB0byB0aGUgcmVhZC1vdXQgYWRkcyB+MC4wNSBhdCAzMDAgcyBhbmQgYSB3aWRlciB0YWlsIGlzIGxldmVsLXRvLWJldHRlciBsYXRlLgoiIiIKaW1wb3J0IG51bXB5IGFzIG5wCgpSVU5HUyA9ICgoNiwgMjU2KSwgKDIwLCAxMjgpKQpDVVRfRlJBQyA9IDAuNSAgIyBvZiB0aGUgZGVzY2VudCB0aW1lOiAxMjggLT4gNjQgICMgKGZ1bGwtZmlkZWxpdHkgQWRhbSBzdGVwcyB3aXRoIHR1bmluZ3MgZnJvemVuLCBzdXJ2aXZvcnMpCgoKZGVmIHNlYXJjaChjdHgpOgogICAgbGIgPSBucC5hc2FycmF5KGN0eC5sYiwgZmxvYXQpOyB1YiA9IG5wLmFzYXJyYXkoY3R4LnViLCBmbG9hdCkKICAgIHNwYW4gPSB1YiAtIGxiCiAgICB0bSA9IG5wLmFzYXJyYXkoY3R4LnR1bmluZ19tYXNrLCBib29sKQogICAgWCA9IG5wLmFzYXJyYXkoY3R4LnRyYW5zcGxhbnRfYWxsKCksIGZsb2F0KQogICAgWCA9IG5wLmNsaXAoWCwgbGIgKyAxZS02ICogc3BhbiwgdWIgLSAxZS02ICogc3BhbikKICAgIFogPSBucC5uYW5fdG9fbnVtKG5wLmNsaXAobnAuYXNhcnJheShjdHgudG9feihYKSwgZmxvYXQpLCAtMTQsIDE0KSkKICAgIGlmIFouc2hhcGVbMF0gPiAxMDI0OgogICAgICAgIFogPSBaW2N0eC5ybmcuY2hvaWNlKFouc2hhcGVbMF0sIDEwMjQsIHJlcGxhY2U9RmFsc2UpXQogICAgciA9ICgtWi5zaGFwZVswXSkgJSA2NAogICAgaWYgcjoKICAgICAgICBaID0gbnAuY29uY2F0ZW5hdGUoW1osIFpbY3R4LnJuZy5pbnRlZ2VycygwLCBaLnNoYXBlWzBdLCByKV1dLCAwKQoKICAgIGRlZiBldih6KToKICAgICAgICBmLCBnID0gY3R4LmV2YWxfeih6KQogICAgICAgIHJldHVybiAobnAubmFuX3RvX251bShucC5hc2FycmF5KGYsIGZsb2F0KSwgbmFuPTFlMywgcG9zaW5mPTFlMywgbmVnaW5mPTFlMyksCiAgICAgICAgICAgICAgICBucC5uYW5fdG9fbnVtKG5wLmFzYXJyYXkoZywgZmxvYXQpKSkKCiAgICBwb29sID0gWgogICAgZm9yIHN0ZXBzLCBrZWVwIGluIFJVTkdTOgogICAgICAgIG0gPSBucC56ZXJvc19saWtlKHBvb2wpOyB2ID0gbnAuemVyb3NfbGlrZShwb29sKQogICAgICAgIGJlc3QgPSBucC5mdWxsKHBvb2wuc2hhcGVbMF0sIG5wLmluZikKICAgICAgICBmb3IgcyBpbiByYW5nZSgxLCBzdGVwcyArIDEpOgogICAgICAgICAgICBmLCBnID0gZXYocG9vbCkKICAgICAgICAgICAgYmVzdCA9IG5wLm1pbmltdW0oYmVzdCwgZikKICAgICAgICAgICAgZyA9IGcuY29weSgpOyBnWzosIHRtXSA9IDAuMAogICAgICAgICAgICBtLCB2LCBkID0gY3R4LmFkYW0obSwgdiwgZywgcykKICAgICAgICAgICAgcG9vbCA9IG5wLmNsaXAocG9vbCAtIDAuMSAqIGQsIC0xNCwgMTQpCiAgICAgICAgcG9vbCA9IHBvb2xbbnAuYXJnc29ydChiZXN0KVs6a2VlcF1dCiAgICAgICAgY3R4LmxvZygiZmZhbm5lYWwgcnVuZyIsIHBvb2wuc2hhcGVbMF0sIGZsb2F0KG5wLm1pbihiZXN0KSkpCgogICAgbSA9IG5wLnplcm9zX2xpa2UocG9vbCk7IHYgPSBucC56ZXJvc19saWtlKHBvb2wpCiAgICB0c3RhcnQgPSBjdHguZWxhcHNlZCgpCiAgICBkdXIgPSBtYXgoY3R4LnJlbWFpbmluZygpIC0gMi4wLCAxLjApICAjIGxyIHJlYWNoZXMgaXRzIGZsb29yIGp1c3QgYmVmb3JlIHRoZSBwaGFzZSBlbmQKICAgIHRfY3V0ID0gdHN0YXJ0ICsgQ1VUX0ZSQUMgKiBkdXIKICAgIGJlc3QgPSBucC5mdWxsKHBvb2wuc2hhcGVbMF0sIG5wLmluZikKICAgIHMgPSAwCiAgICB3aGlsZSBUcnVlOgogICAgICAgIHMgKz0gMQogICAgICAgIGYsIGcgPSBldihwb29sKQogICAgICAgIGJlc3QgPSBucC5taW5pbXVtKGJlc3QsIGYpCiAgICAgICAgaWYgcG9vbC5zaGFwZVswXSA+IDY0IGFuZCBjdHguZWxhcHNlZCgpID49IHRfY3V0OgogICAgICAgICAgICBvID0gbnAuYXJnc29ydChiZXN0KVs6NjRdCiAgICAgICAgICAgIHBvb2wsIG0sIHYsIGJlc3QsIGcgPSBwb29sW29dLCBtW29dLCB2W29dLCBiZXN0W29dLCBnW29dCiAgICAgICAgICAgIGN0eC5sb2coImZmd2lkZSBjdXQiLCBzLCBmbG9hdChiZXN0WzBdKSwgZmxvYXQoYmVzdFstMV0pKQogICAgICAgIGZyYWMgPSBtaW4oKGN0eC5lbGFwc2VkKCkgLSB0c3RhcnQpIC8gZHVyLCAxLjApCiAgICAgICAgbHIgPSAwLjEyICogKDEgLSBmcmFjKSArIDAuMDE1CiAgICAgICAgbSwgdiwgZCA9IGN0eC5hZGFtKG0sIHYsIGcsIHMpCiAgICAgICAgc3RlcCA9IGxyICogZAogICAgICAgIHN0ZXBbOiwgdG1dICo9IDAuMwogICAgICAgIHBvb2wgPSBucC5jbGlwKHBvb2wgLSBzdGVwLCAtMTQsIDE0KQo=").decode()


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
    m = Path(out.rstrip("/") + ".ffwide") / "ffwide.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(METHOD_CODE)
    ct1 = os.environ.get("HX5_CT1_DIR", os.path.join(src, "ct1"))
    sys.path.insert(0, ct1)
    import global_phase
    add_async(global_phase.RaceContext)
    import algo
    add_tailwide(algo.CT1)
    print(f"c1_ffwide_runner: tail 2R to prog {WIDE_CUT_PROG}; global-frac {GLOBAL_FRAC}; method {m}; RaceContext gains lowfi_compile_async/ready/wait", flush=True)
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", GLOBAL_FRAC, "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner
    hx5_runner.main()


if __name__ == "__main__":
    main()

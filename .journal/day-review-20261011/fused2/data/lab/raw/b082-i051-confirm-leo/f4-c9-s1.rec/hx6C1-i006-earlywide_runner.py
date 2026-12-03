#!/usr/bin/env python3
"""C1 runner for earlywide (runner kind): i005 (tailwide) with the hand-over at global-frac 0.27 (324 s of 1,200)
instead of 0.40, racing module sw128e (sw128 adjusted to the shorter phase), embedded below. Parent text follows.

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

GLOBAL_FRAC = "0.27"
METHOD_CODE = base64.b64decode("IiIiQzEgUjYgc3cxMjhlOiBzdzEyOCBmb3IgYSBwaGFzZSBlbmRpbmcgYXQgMzI0IHMgKGdsb2JhbC1mcmFjIDAuMjcpOiB0aGUgbG93LWZpIHJhY2UgcnVucyB3aGVuZXZlciB0aGUgcGhhc2UKaXMgbG9uZ2VyIHRoYW4gMjUwIHMgKG5vdCAzMzAgcyksIGFuZCB0aGUgcmFjZSBtYXkgcnVuIHVudGlsIDI5OCBzIChhcyBpbiBzdzEyOCdzIDQ4MC1zIHBoYXNlKSwgbm90IDAuNjIgb2YgdGhlCnBoYXNlLiBFdmVyeXRoaW5nIGVsc2UgaXMgc3cxMjguCgpQYXJlbnQgc3cxMjg6IEJBU0UncyByYWNlIHN3aXRjaGluZyB0byBmdWxsIGZpZGVsaXR5IGF0IDEyOCAoaTAwMSdzIGxldmVyLCB3aXRob3V0IGl0cyBoZWFkKSwgdGhlbiBhIGZ1bGwtZmlkZWxpdHkKc2VsZWN0aW9uIHJ1bmc6IGFsbCAxMjggcmFjZSBzdXJ2aXZvcnMgZGVzY2VuZCBhdCBmdWxsIGZpZGVsaXR5ICh0dW5pbmdzIGZyZWUsIEJBU0UncyBkZXNjZW50KSBmb3IgYSBxdWFydGVyIG9mIHRoZQpyZW1haW5pbmcgcGhhc2UsIGFuZCB0aGUgNjQgd2l0aCB0aGUgYmVzdCBmdWxsLWZpZGVsaXR5IHZhbHVlIHNvIGZhciBjb250aW51ZSB0byB0aGUgaGFuZC1vdmVyLgoKaTAwMSAoYjAwNik6IHRoZSAzMDAtcyBnYWluIGNhbWUgZnJvbSB0aGUgZWFybGllciBzd2l0Y2g7IGl0cyBmdWxsLWZpIGhlYWQgbmV2ZXIgYmVhdCB0aGUgcmFjZSBzdXJ2aXZvcnMgYW5kIGRlbGF5ZWQKdGhlIHJhY2UgfjIwIHMuIEJBU0UgcGlja3MgaXRzIGZpbmFsIDY0IGZyb20gb25lIGZ1bGwtZmkgZXZhbHVhdGlvbiBvZiAxMjggcm93cyB3aG9zZSB0dW5pbmdzIHdlcmUgZnJvemVuIGR1cmluZyB0aGUKbG93LWZpIHJhY2UsIHNvIHRoZSBoYW5kLW92ZXIgYmFzaW4gaXMgZGVjaWRlZCBiZWZvcmUgYW55IGZ1bGwtZmkgZGVzY2VudC4gUmFjaW5nIDEyOCBhdCBmdWxsIGZpZGVsaXR5IGZpcnN0IGxldHMKdGhlIGN1dCBzZWUgd2hpY2ggYmFzaW5zIGRlc2NlbmQsIG5vdCB3aGVyZSB0aGV5IHN0YXJ0LgoiIiIKaW1wb3J0IG51bXB5IGFzIG5wCgpGSUQgPSAxMApTRUxfRlJBQyA9IDAuMjUgICMgb2YgdGhlIHRpbWUgbGVmdCBhdCB0aGUgc3dpdGNoOiBmdWxsLWZpIGRlc2NlbnQgb2YgYWxsIDEyOCBiZWZvcmUgdGhlIGN1dCB0byA2NAoKCmRlZiBzZWFyY2goY3R4KToKICAgIGxiID0gbnAuYXNhcnJheShjdHgubGIsIGZsb2F0KTsgdWIgPSBucC5hc2FycmF5KGN0eC51YiwgZmxvYXQpCiAgICBzcGFuID0gdWIgLSBsYgogICAgdG0gPSBucC5hc2FycmF5KGN0eC50dW5pbmdfbWFzaywgYm9vbCkKICAgIFggPSBucC5hc2FycmF5KGN0eC50cmFuc3BsYW50X2FsbCgpLCBmbG9hdCkKICAgIFggPSBucC5jbGlwKFgsIGxiICsgMWUtNiAqIHNwYW4sIHViIC0gMWUtNiAqIHNwYW4pCiAgICBaID0gbnAubmFuX3RvX251bShucC5jbGlwKG5wLmFzYXJyYXkoY3R4LnRvX3ooWCksIGZsb2F0KSwgLTE0LCAxNCkpCiAgICBpZiBaLnNoYXBlWzBdID4gMTAyNDoKICAgICAgICBaID0gWltjdHgucm5nLmNob2ljZShaLnNoYXBlWzBdLCAxMDI0LCByZXBsYWNlPUZhbHNlKV0KCiAgICBkZWYgcGFkKEEpOgogICAgICAgIHIgPSAoLUEuc2hhcGVbMF0pICUgNjQKICAgICAgICByZXR1cm4gbnAuY29uY2F0ZW5hdGUoW0EsIEFbY3R4LnJuZy5pbnRlZ2VycygwLCBBLnNoYXBlWzBdLCByKV1dLCAwKSBpZiByIGVsc2UgQQogICAgWiA9IHBhZChaKQoKICAgIGRlZiBldih6LCBmaWQpOgogICAgICAgIGYsIGcgPSBjdHguZXZhbF96KHopIGlmIGZpZCA+PSA1MCBlbHNlIGN0eC5ldmFsX3pfbG93ZmkoeiwgZmlkKQogICAgICAgIHJldHVybiAobnAubmFuX3RvX251bShucC5hc2FycmF5KGYsIGZsb2F0KSwgbmFuPTFlMywgcG9zaW5mPTFlMywgbmVnaW5mPTFlMyksCiAgICAgICAgICAgICAgICBucC5uYW5fdG9fbnVtKG5wLmFzYXJyYXkoZywgZmxvYXQpKSkKCiAgICBkZWYgZnJvemVuX3JhY2Uoeiwgc3RlcHMsIGxyKToKICAgICAgICBtID0gbnAuemVyb3NfbGlrZSh6KTsgdiA9IG5wLnplcm9zX2xpa2UoeikKICAgICAgICBiZXN0ID0gbnAuZnVsbCh6LnNoYXBlWzBdLCBucC5pbmYpCiAgICAgICAgZm9yIHMgaW4gcmFuZ2UoMSwgc3RlcHMgKyAxKToKICAgICAgICAgICAgZiwgZyA9IGV2KHosIEZJRCkKICAgICAgICAgICAgYmVzdCA9IG5wLm1pbmltdW0oYmVzdCwgZikKICAgICAgICAgICAgZyA9IGcuY29weSgpOyBnWzosIHRtXSA9IDAuMAogICAgICAgICAgICBtLCB2LCBkID0gY3R4LmFkYW0obSwgdiwgZywgcykKICAgICAgICAgICAgeiA9IG5wLmNsaXAoeiAtIGxyICogZCwgLTE0LCAxNCkKICAgICAgICAgICAgaWYgY3R4LnJlbWFpbmluZygpIDwgMjoKICAgICAgICAgICAgICAgIGJyZWFrCiAgICAgICAgcmV0dXJuIHosIGJlc3QKCiAgICBwaGFzZV9lbmQgPSBjdHguZWxhcHNlZCgpICsgY3R4LnJlbWFpbmluZygpCiAgICBwb29sID0gWgogICAgaWYgY3R4LnJlbWFpbmluZygpID4gMjUwOgogICAgICAgIGV2KFpbOjY0XSwgRklEKSAgIyBidWlsZHMgdGhlIGxvdy1maSBlbmdpbmUgKGFzIEJBU0UpCiAgICAgICAgdF9sYXRlc3QgPSBwaGFzZV9lbmQgLSAyNi4wICAjIDI5OCBzIG9mIGEgMzI0LXMgcGhhc2UKICAgICAgICB3aGlsZSBwb29sLnNoYXBlWzBdID4gMTI4IGFuZCBjdHguZWxhcHNlZCgpIDwgdF9sYXRlc3Q6CiAgICAgICAgICAgIHosIGJlc3QgPSBmcm96ZW5fcmFjZShwb29sLCA1MCwgMC4xKQogICAgICAgICAgICBwb29sID0geltucC5hcmdzb3J0KGJlc3QpWzptYXgoMTI4LCBwb29sLnNoYXBlWzBdIC8vIDIpXV0KICAgICAgICAgICAgY3R4LmxvZygic3cxMjggcnVuZyIsIHBvb2wuc2hhcGVbMF0sIGZsb2F0KG5wLm1pbihiZXN0KSkpCiAgICAgICAgcG9vbCA9IHBhZChwb29sKQogICAgZWxzZToKICAgICAgICBwb29sID0gWls6MTI4XQoKICAgICMgZnVsbCBmaWRlbGl0eTogQkFTRSdzIGRlc2NlbnQgc2NoZWR1bGUgb3ZlciB0aGUgd2hvbGUgcmVtYWluaW5nIHBoYXNlOyBzZWxlY3Rpb24gcnVuZyBvbiAxMjggZmlyc3QKICAgIHRzdGFydCA9IGN0eC5lbGFwc2VkKCkKICAgIGR1ciA9IG1heChjdHgucmVtYWluaW5nKCksIDEuMCkKICAgIHRfY3V0ID0gdHN0YXJ0ICsgU0VMX0ZSQUMgKiBkdXIKICAgIG0gPSBucC56ZXJvc19saWtlKHBvb2wpOyB2ID0gbnAuemVyb3NfbGlrZShwb29sKQogICAgYmVzdCA9IG5wLmZ1bGwocG9vbC5zaGFwZVswXSwgbnAuaW5mKQogICAgcyA9IDAKICAgIGN1dCA9IHBvb2wuc2hhcGVbMF0gPD0gNjQKICAgIHdoaWxlIFRydWU6CiAgICAgICAgcyArPSAxCiAgICAgICAgZiwgZyA9IGV2KHBvb2wsIDUwKQogICAgICAgIGJlc3QgPSBucC5taW5pbXVtKGJlc3QsIGYpCiAgICAgICAgaWYgbm90IGN1dCBhbmQgY3R4LmVsYXBzZWQoKSA+PSB0X2N1dDoKICAgICAgICAgICAgbyA9IG5wLmFyZ3NvcnQoYmVzdClbOjY0XQogICAgICAgICAgICBwb29sLCBtLCB2LCBiZXN0LCBmLCBnID0gcG9vbFtvXSwgbVtvXSwgdltvXSwgYmVzdFtvXSwgZltvXSwgZ1tvXQogICAgICAgICAgICBjdXQgPSBUcnVlCiAgICAgICAgICAgIGN0eC5sb2coInN3MTI4IGN1dCIsIHMsIGZsb2F0KGJlc3RbMF0pLCBmbG9hdChiZXN0Wy0xXSkpCiAgICAgICAgZnJhYyA9IG1pbigoY3R4LmVsYXBzZWQoKSAtIHRzdGFydCkgLyBkdXIsIDEuMCkKICAgICAgICBsciA9IDAuMTIgKiAoMSAtIGZyYWMpICsgMC4wMTUKICAgICAgICBtLCB2LCBkID0gY3R4LmFkYW0obSwgdiwgZywgcykKICAgICAgICBzdGVwID0gbHIgKiBkCiAgICAgICAgc3RlcFs6LCB0bV0gKj0gMC4zCiAgICAgICAgcG9vbCA9IG5wLmNsaXAocG9vbCAtIHN0ZXAsIC0xNCwgMTQpCg==").decode()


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
    m = Path(out.rstrip("/") + ".earlywide") / "sw128e.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(METHOD_CODE)
    ct1 = os.environ.get("HX5_CT1_DIR", os.path.join(src, "ct1"))
    sys.path.insert(0, ct1)
    import global_phase
    add_async(global_phase.RaceContext)
    import algo
    add_tailwide(algo.CT1)
    print(f"c1_earlywide_runner: tail 2R to prog {WIDE_CUT_PROG}; global-frac {GLOBAL_FRAC}; method {m}; RaceContext gains lowfi_compile_async/ready/wait", flush=True)
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", GLOBAL_FRAC, "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner
    hx5_runner.main()


if __name__ == "__main__":
    main()

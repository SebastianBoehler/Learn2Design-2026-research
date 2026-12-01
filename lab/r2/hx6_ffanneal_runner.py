#!/usr/bin/env python3
# Copied unchanged from l2d-hx6/C1/hx6-lab/methods/c1_ffanneal_runner.py (HX6 C1 idea i007, sha256 4d3dda4962e12329) for a lab screen.
"""C1 runner for ffanneal (runner kind): i006's runner (8-lineage tail) with global-frac 0.25 (hand-over at 300 s) and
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
METHOD_CODE = base64.b64decode("IiIiQzEgUjcgZmZhbm5lYWwgKHJ1biBieSBjMV9mZmFubmVhbF9ydW5uZXIucHksIGdsb2JhbC1mcmFjIDAuMjU6IHRoZSBwaGFzZSBlbmRzIGF0IDMwMCBzIG9mIDEsMjAwKTogZmZyYWNlJ3MKZnVsbC1maWRlbGl0eSBmcmFtZSAobm8gbG93LWZpIGVuZ2luZTogMTAyNCBzdGFydHMgeCA2IGZyb3plbiBzdGVwcyAtPiAyNTYgeCAyMCAtPiA2NCksIHRoZW4gQkFTRSdzIDY0LXJvdyBkZXNjZW50CndpdGggaXRzIGxyIGFubmVhbGVkIGZyb20gMC4xMiB0byAwLjAxNSBieSB0aGUgZW5kIG9mIHRoZSBwaGFzZSwgc28gdGhlIDMwMC1zIHJlYWQtb3V0IHNlZXMgZnVsbHkgYW5uZWFsZWQgcm93czsKdGhlbiBpMDA2J3MgOC1saW5lYWdlIFMyZlRYIHRhaWwgZm9yIDkwMCBzLgoKRXZpZGVuY2U6IG1haW4tbGFiIGZmcmFjZSAoaTAyMSkgd2FzIH4wLjEzNSBkZWVwZXIgdGhhbiBCQVNFIGF0IDMwMCBzIGFuZCB+MC4wNSBzaGFsbG93ZXIgYXQgMSwyMDAgcyB3aXRoIEJBU0Uncwo0LXJvdyB0YWlsOyBDMSBpMDA2IHNob3dlZCBhbm5lYWxpbmcgdG8gdGhlIHJlYWQtb3V0IGFkZHMgfjAuMDUgYXQgMzAwIHMgYW5kIGEgd2lkZXIgdGFpbCBpcyBsZXZlbC10by1iZXR0ZXIgbGF0ZS4KIiIiCmltcG9ydCBudW1weSBhcyBucAoKUlVOR1MgPSAoKDYsIDI1NiksICgyMCwgNjQpKSAgIyAoZnVsbC1maWRlbGl0eSBBZGFtIHN0ZXBzIHdpdGggdHVuaW5ncyBmcm96ZW4sIHN1cnZpdm9ycykKCgpkZWYgc2VhcmNoKGN0eCk6CiAgICBsYiA9IG5wLmFzYXJyYXkoY3R4LmxiLCBmbG9hdCk7IHViID0gbnAuYXNhcnJheShjdHgudWIsIGZsb2F0KQogICAgc3BhbiA9IHViIC0gbGIKICAgIHRtID0gbnAuYXNhcnJheShjdHgudHVuaW5nX21hc2ssIGJvb2wpCiAgICBYID0gbnAuYXNhcnJheShjdHgudHJhbnNwbGFudF9hbGwoKSwgZmxvYXQpCiAgICBYID0gbnAuY2xpcChYLCBsYiArIDFlLTYgKiBzcGFuLCB1YiAtIDFlLTYgKiBzcGFuKQogICAgWiA9IG5wLm5hbl90b19udW0obnAuY2xpcChucC5hc2FycmF5KGN0eC50b196KFgpLCBmbG9hdCksIC0xNCwgMTQpKQogICAgaWYgWi5zaGFwZVswXSA+IDEwMjQ6CiAgICAgICAgWiA9IFpbY3R4LnJuZy5jaG9pY2UoWi5zaGFwZVswXSwgMTAyNCwgcmVwbGFjZT1GYWxzZSldCiAgICByID0gKC1aLnNoYXBlWzBdKSAlIDY0CiAgICBpZiByOgogICAgICAgIFogPSBucC5jb25jYXRlbmF0ZShbWiwgWltjdHgucm5nLmludGVnZXJzKDAsIFouc2hhcGVbMF0sIHIpXV0sIDApCgogICAgZGVmIGV2KHopOgogICAgICAgIGYsIGcgPSBjdHguZXZhbF96KHopCiAgICAgICAgcmV0dXJuIChucC5uYW5fdG9fbnVtKG5wLmFzYXJyYXkoZiwgZmxvYXQpLCBuYW49MWUzLCBwb3NpbmY9MWUzLCBuZWdpbmY9MWUzKSwKICAgICAgICAgICAgICAgIG5wLm5hbl90b19udW0obnAuYXNhcnJheShnLCBmbG9hdCkpKQoKICAgIHBvb2wgPSBaCiAgICBmb3Igc3RlcHMsIGtlZXAgaW4gUlVOR1M6CiAgICAgICAgbSA9IG5wLnplcm9zX2xpa2UocG9vbCk7IHYgPSBucC56ZXJvc19saWtlKHBvb2wpCiAgICAgICAgYmVzdCA9IG5wLmZ1bGwocG9vbC5zaGFwZVswXSwgbnAuaW5mKQogICAgICAgIGZvciBzIGluIHJhbmdlKDEsIHN0ZXBzICsgMSk6CiAgICAgICAgICAgIGYsIGcgPSBldihwb29sKQogICAgICAgICAgICBiZXN0ID0gbnAubWluaW11bShiZXN0LCBmKQogICAgICAgICAgICBnID0gZy5jb3B5KCk7IGdbOiwgdG1dID0gMC4wCiAgICAgICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgICAgICBwb29sID0gbnAuY2xpcChwb29sIC0gMC4xICogZCwgLTE0LCAxNCkKICAgICAgICBwb29sID0gcG9vbFtucC5hcmdzb3J0KGJlc3QpWzprZWVwXV0KICAgICAgICBjdHgubG9nKCJmZmFubmVhbCBydW5nIiwgcG9vbC5zaGFwZVswXSwgZmxvYXQobnAubWluKGJlc3QpKSkKCiAgICBtID0gbnAuemVyb3NfbGlrZShwb29sKTsgdiA9IG5wLnplcm9zX2xpa2UocG9vbCkKICAgIHRzdGFydCA9IGN0eC5lbGFwc2VkKCkKICAgIGR1ciA9IG1heChjdHgucmVtYWluaW5nKCkgLSAyLjAsIDEuMCkgICMgbHIgcmVhY2hlcyBpdHMgZmxvb3IganVzdCBiZWZvcmUgdGhlIHBoYXNlIGVuZAogICAgcyA9IDAKICAgIHdoaWxlIFRydWU6CiAgICAgICAgcyArPSAxCiAgICAgICAgZiwgZyA9IGV2KHBvb2wpCiAgICAgICAgZnJhYyA9IG1pbigoY3R4LmVsYXBzZWQoKSAtIHRzdGFydCkgLyBkdXIsIDEuMCkKICAgICAgICBsciA9IDAuMTIgKiAoMSAtIGZyYWMpICsgMC4wMTUKICAgICAgICBtLCB2LCBkID0gY3R4LmFkYW0obSwgdiwgZywgcykKICAgICAgICBzdGVwID0gbHIgKiBkCiAgICAgICAgc3RlcFs6LCB0bV0gKj0gMC4zCiAgICAgICAgcG9vbCA9IG5wLmNsaXAocG9vbCAtIHN0ZXAsIC0xNCwgMTQpCg==").decode()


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
    m = Path(out.rstrip("/") + ".ffanneal") / "ffanneal.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(METHOD_CODE)
    ct1 = os.environ.get("HX5_CT1_DIR", os.path.join(src, "ct1"))
    sys.path.insert(0, ct1)
    import global_phase
    add_async(global_phase.RaceContext)
    import algo
    add_tailwide(algo.CT1)
    print(f"c1_ffanneal_runner: tail 2R to prog {WIDE_CUT_PROG}; global-frac {GLOBAL_FRAC}; method {m}; RaceContext gains lowfi_compile_async/ready/wait", flush=True)
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", GLOBAL_FRAC, "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner
    hx5_runner.main()


if __name__ == "__main__":
    main()

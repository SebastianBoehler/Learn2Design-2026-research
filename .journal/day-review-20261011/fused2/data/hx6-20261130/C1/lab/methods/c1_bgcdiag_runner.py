#!/usr/bin/env python3
"""C1 runner for bgcdiag (diagnostic; same runner as bgc, embedded module hx6-lab/methods/bgcdiag.py): BASE's pipeline (hx5_runner, CT1 global policy 0.40, S2fTX tail) whose racing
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

METHOD_CODE = base64.b64decode("IiIiQzEgZGlhZ25vc3RpYyBmb3IgYmdjOiBiYWNrZ3JvdW5kIGxvdy1maSBjb21waWxlIHdpdGggdGhlIG1haW4gdGhyZWFkIGlkbGUgKHNsZWVwLXBvbGwpLCB0byB0aW1lIHRoZSBjb21waWxlCndpdGhvdXQgR1BVL2hvc3QgY29udGVudGlvbjsgYWZ0ZXJ3YXJkcyBhIHBsYWluIGZ1bGwtZmlkZWxpdHkgZGVzY2VudCBvbiA2NCB0cmFuc3BsYW50cyBzbyB0aGUgcnVuIGhhcyBhIHZhbHVlLiIiIgppbXBvcnQgdGltZQoKaW1wb3J0IG51bXB5IGFzIG5wCgoKZGVmIHNlYXJjaChjdHgpOgogICAgbGIgPSBucC5hc2FycmF5KGN0eC5sYiwgZmxvYXQpOyB1YiA9IG5wLmFzYXJyYXkoY3R4LnViLCBmbG9hdCkKICAgIFggPSBucC5jbGlwKG5wLmFzYXJyYXkoY3R4LnRyYW5zcGxhbnRfYWxsKCksIGZsb2F0KSwgbGIgKyAxZS02ICogKHViIC0gbGIpLCB1YiAtIDFlLTYgKiAodWIgLSBsYikpCiAgICBaID0gbnAubmFuX3RvX251bShucC5jbGlwKG5wLmFzYXJyYXkoY3R4LnRvX3ooWCksIGZsb2F0KSwgLTE0LCAxNCkpCiAgICBaID0gWltjdHgucm5nLmNob2ljZShaLnNoYXBlWzBdLCA2NCwgcmVwbGFjZT1GYWxzZSldCiAgICB0MCA9IGN0eC5lbGFwc2VkKCkKICAgIGN0eC5sb3dmaV9jb21waWxlX2FzeW5jKFosIDEwKQogICAgd2hpbGUgbm90IGN0eC5sb3dmaV9yZWFkeSgpIGFuZCBjdHgucmVtYWluaW5nKCkgPiAzOgogICAgICAgIHRpbWUuc2xlZXAoMS4wKQogICAgY3R4LmxvZygiYmdjZGlhZyBpZGxlIGNvbXBpbGU6IHN0YXJ0IiwgdDAsICJyZWFkeSIsIGN0eC5sb3dmaV9yZWFkeSgpLCAid2FpdCByZXN1bHQiLCBjdHgubG93ZmlfY29tcGlsZV93YWl0KCkKICAgICAgICAgICAgaWYgY3R4Lmxvd2ZpX3JlYWR5KCkgZWxzZSBOb25lKQogICAgbSA9IG5wLnplcm9zX2xpa2UoWik7IHYgPSBucC56ZXJvc19saWtlKFopCiAgICBzID0gMAogICAgd2hpbGUgVHJ1ZToKICAgICAgICBzICs9IDEKICAgICAgICBmLCBnID0gY3R4LmV2YWxfeihaKQogICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBucC5uYW5fdG9fbnVtKGcpLCBzKQogICAgICAgIFogPSBucC5jbGlwKFogLSAwLjEgKiBkLCAtMTQsIDE0KQo=").decode()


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
    m = Path(out.rstrip("/") + ".bgc") / "bgcdiag.py"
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

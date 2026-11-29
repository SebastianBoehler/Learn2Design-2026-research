"""ST2 step 3 runner: GS1's global40 (CT1 runner, policy `global`, frozen steered-r14 racing; lab/ct1 unchanged) with
the racing's library transplants built by lab/st2/structural.py instead of s2ft_base.transplant.

    ST2_TRANSPLANT=struct|loose python runner_struct.py --policy global --global-frac 0.40 --threshold -0.3 \
        --steered <steered-r14.py> <CT1 / H2H ctl flags>
Only RaceContext.transplant changes (the racing's library rows); fresh resonant starts, the hand-over, S2fTX's own
fallback audition and kicks are untouched. The mode and structural.py's sha256 go into result.json's ct1 record
(global_phase info) through the patched run_global.
"""
import hashlib
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CT1 = Path(os.environ.get("ST2_CT1_DIR", HERE.parent / "ct1"))
sys.path.insert(0, str(CT1))
sys.path.insert(0, str(HERE))
MODES = {"struct": True, "loose": False}


def main():
    mode = os.environ.get("ST2_TRANSPLANT", "")
    if mode not in MODES:
        raise SystemExit(f"ST2_TRANSPLANT must be one of {sorted(MODES)}, got {mode!r}")
    import global_phase
    import numpy as np
    import structural as S
    sha = hashlib.sha256((HERE / "structural.py").read_bytes()).hexdigest()

    def transplant(self, entry):
        x, _ = S.structural(entry["kv"], entry["topology"], self.keys, self.topology, self.lb, self.ub,
                            strict=MODES[mode])
        return np.asarray(x, float)

    global_phase.RaceContext.transplant = transplant
    orig = global_phase.run_global

    def run_global(alg, library, orbit):
        z, m, info = orig(alg, library, orbit)
        info.update(st2_transplant=mode, st2_structural_sha256=sha)
        return z, m, info

    global_phase.run_global = run_global  # algo.py imports run_global from global_phase at call time
    import runner
    runner.main()


if __name__ == "__main__":
    main()

"""GS1 anneal40 runner: CT1's runner (lab/ct1/runner.py, unchanged) with policy `global`, whose racing module is
replaced by lab/gs1/anneal.py (sha256 pinned below and recorded as ct1.global_phase.steered_sha256).

    python runner_anneal.py --policy global --global-frac 0.40 --threshold -0.3 --steered <anneal.py> <CT1 flags>
GS1_ANNEAL_CALIBRATE=1 skips the hash pin (calibration only, never scored).
"""
import hashlib
import importlib.util
import os
import sys
from pathlib import Path

ANNEAL_SHA = "57a9b2918b99764ac023658dd2254880e24e0ca9506046e1ec6dd30d022e9d81"  # lab/gs1/anneal.py with SIGMA0 = 0.05
CT1 = Path(os.environ.get("GS1_CT1_DIR", Path(__file__).resolve().parents[1] / "ct1"))
sys.path.insert(0, str(CT1))


def load_anneal(path):
    code = Path(path).read_bytes()
    sha = hashlib.sha256(code).hexdigest()
    if os.environ.get("GS1_ANNEAL_CALIBRATE") != "1" and sha != ANNEAL_SHA:
        raise RuntimeError(f"anneal module hash {sha[:12]} != pinned {str(ANNEAL_SHA)[:12]}")
    spec = importlib.util.spec_from_file_location("gs1_anneal", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, sha


def main():
    import global_phase
    global_phase.load_steered = load_anneal
    import runner
    runner.main()


if __name__ == "__main__":
    main()

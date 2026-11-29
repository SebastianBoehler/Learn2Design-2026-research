"""HX5 run (executes on Galvani): CT1's runner (lab/ct1/runner.py, unchanged) with policy `global`, whose racing
module is the HX5 candidate given by --steered (no hash pin; its sha256 is recorded as ct1.global_phase.steered_sha256).

Two additions, applied identically to the base (steered-r14) and every candidate:
  * the racing's ctx.rng and the 256 fresh resonant starts are seeded by (topology seed, optimizer seed), so the two
    optimizer seeds of a topology are two draws of the whole method, not only of the S2fTX tail;
  * ctx.donor_diag[i] (aligned with ctx.library[i]; None if unknown) and ctx.diag_cols: ST1's power diagnostics of
    each donor on its own topology (HX4 deviation v3 table, env HX5_DIAG);
  * owner update (learned priors): if the candidate defines prepare(train), it runs once BEFORE the objective is built
    (outside the official clock, wall time recorded as offline cost, limit PREPARE_MAX_S) on HX5's training set (env
    HX5_TRAIN, lab/hx5/train_data.py: no R4, fresh-set-4 or HX5 development orbit); its return value is ctx.prepared.
    A run whose prepare exceeds the limit or raises is recorded and has no value. ctx.gen is None (reserved for GM1).

    python hx5_runner.py --policy global --global-frac 0.40 --threshold -0.3 --steered CAND.py <CT1/S2fTX flags>
"""
import hashlib
import importlib.util
import json
import os
import sys
from pathlib import Path

import time

import numpy as np

CT1 = Path(os.environ.get("HX5_CT1_DIR", Path(__file__).resolve().parents[1] / "ct1"))
sys.path.insert(0, str(CT1))
RNG_TAG = 20261126  # HX1 Context's tag; HX5 appends the optimizer seed
PREPARE_MAX_S = 600.0
_LOADED = {}


def opt_seed(argv):
    for i, a in enumerate(argv):
        if a == "--optimizer-seed":
            return int(argv[i + 1])
        if a.startswith("--optimizer-seed="):
            return int(a.split("=", 1)[1])
    raise SystemExit("HX5 runner needs --optimizer-seed")


def load_candidate(path):
    """One module instance per run (prepare's state and the racing share it)."""
    key = str(Path(path).resolve())
    if key not in _LOADED:
        code = Path(path).read_bytes()
        spec = importlib.util.spec_from_file_location("hx5_candidate", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _LOADED[key] = (mod, hashlib.sha256(code).hexdigest())
    return _LOADED[key]


def arg(argv, name):
    for i, a in enumerate(argv):
        if a == name:
            return argv[i + 1]
    return None


def run_prepare(mod, out):
    """Offline stage: prepare(train) before the objective exists. Returns its value; exits on violation."""
    rec = dict(prepare=hasattr(mod, "prepare"), prepare_s=None, prepare_error=None, limit_s=PREPARE_MAX_S)
    prepared = None
    if rec["prepare"]:
        import gzip
        p = os.environ["HX5_TRAIN"]
        with gzip.open(p, "rb") as fh:
            train = json.loads(fh.read())["entries"]
        rec["train_sha256"], rec["train_n"] = hashlib.sha256(Path(p).read_bytes()).hexdigest(), len(train)
        t0 = time.time()
        try:
            prepared = mod.prepare(train)
        except Exception as e:  # noqa: BLE001  (recorded; the run has no value)
            import traceback
            rec["prepare_error"] = traceback.format_exc()[-3000:]
        rec["prepare_s"] = round(time.time() - t0, 1)
    Path(out + ".hx5.json").write_text(json.dumps(rec, indent=1))
    print(f"hx5 prepare: {rec['prepare']} {rec['prepare_s']} s", flush=True)
    if rec["prepare_error"] or (rec["prepare_s"] or 0) > PREPARE_MAX_S:
        print(rec["prepare_error"] or f"prepare exceeded {PREPARE_MAX_S} s", flush=True)
        raise SystemExit(3)
    return prepared


def diag_rows(library, table):
    return [table.get(f"{e.get('topology')}|{float(e.get('loss', 0.0)):.6f}") for e in library]


def patch(global_phase, o, table, cols, prepared=None):
    global_phase.load_steered = load_candidate
    fresh = global_phase.fresh_starts

    def fresh_starts(n, lb, ub, tuning_mask, seed):
        return fresh(n, lb, ub, tuning_mask, int(seed) + (int(o) << 32))

    global_phase.fresh_starts = fresh_starts
    init = global_phase.RaceContext.__init__

    def race_init(self, *a, **k):
        init(self, *a, **k)
        seed = a[11] if len(a) > 11 else k["seed"]
        self.rng = np.random.default_rng([RNG_TAG, int(seed), int(o)])
        self.donor_diag, self.diag_cols = diag_rows(self.library, table), tuple(cols)
        self.prepared, self.gen = prepared, None

    global_phase.RaceContext.__init__ = race_init


def main():
    o = opt_seed(sys.argv[1:])
    mod, _ = load_candidate(arg(sys.argv[1:], "--steered"))
    prepared = run_prepare(mod, arg(sys.argv[1:], "--out"))
    p = os.environ.get("HX5_DIAG")
    tab = json.loads(Path(p).read_text()) if p else dict(columns=[], rows={})
    import global_phase
    patch(global_phase, o, tab["rows"], tab["columns"], prepared)
    print(f"hx5 runner: optimizer seed {o} folded into racing rng and fresh starts; donor table "
          f"{hashlib.sha256(Path(p).read_bytes()).hexdigest()[:12] if p else 'none'} ({len(tab['rows'])} keys)",
          flush=True)
    import runner
    runner.main()


if __name__ == "__main__":
    main()

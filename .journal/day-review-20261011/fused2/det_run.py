"""Deterministic short S2fTX run (evaluation budget, no time budget) for the regression tests.

    PYTHONPATH=<differometor-fast>/src python det_run.py CODE_DIR MAX_EVALS OUT.json [JSON_KWARGS]

CODE_DIR is the directory whose s2ftx.py is imported (fused/ = archived S2fTX, fused2/ = this one);
JSON_KWARGS are extra S2fTX constructor kwargs (fused2 only). Progress is evals-only (max_time None),
so the run is bitwise reproducible; writes the logged history, phase log (timings stripped) and stats.
"""
import json, re, sys

code_dir, max_evals, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
kwargs = json.loads(sys.argv[4]) if len(sys.argv) > 4 else {}
sys.path.insert(0, code_dir)
import numpy as np  # noqa: E402
import differometor_fast as dff  # noqa: E402
from s2ftx import S2fTX  # noqa: E402

o = dff.make_fast_objective(1491006541, jit_vmaps=True, max_time=None, max_evals=max_evals, verbose=0,
                            save_batched_params_history=True, save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
alg = S2fTX(k_steps=8, commit_rows_x=2, **kwargs)
alg.library_cap, alg.rungs = 32, ((512, 4), (40, 4), (32, 4))
alg.optimize(o, random_seed=3)
hist = [None if l is None else np.atleast_1d(np.asarray(l, float)).tolist() for l in o.loss_history]
params = [np.asarray(p, float).tolist() for p in o.params_history]
feas = [None if f is None else np.atleast_1d(np.asarray(f, bool)).tolist() for f in o.is_feasible_history]
log = [re.sub(r"\d+(\.\d+)?s\b", "<t>", m) for m in alg.phase_log]
stats = {k: v for k, v in alg.stats.items() if k != 'fused_seconds'}
json.dump(dict(loss=hist, params=params, feasible=feas, phase_log=log, stats=stats,
               best_feasible=alg.best_feasible), open(out, 'w'))

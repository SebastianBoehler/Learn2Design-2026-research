"""Parameter keys and bounds per topology seed from the public generator (HX1 records lack lb/ub), cached as JSON."""
import json, sys
from functools import lru_cache

import sites as S

CACHE = S.DATA / "bounds.json"


@lru_cache(maxsize=None)
def _all():
    return json.loads(CACHE.read_text()) if CACHE.exists() else {}


def bounds(seed, keys=None):
    """(lb, ub) lists for a topology seed; checks the keys against a record's keys when given."""
    d = _all()
    if str(seed) not in d:
        sys.path.insert(0, str(S.F2))
        from dfbench.problems.uifo.uifo_problem import UIFOProblem
        import s2ft_base as B
        p = UIFOProblem(size=3, topology_seed=int(seed))
        b = [list(map(float, row)) for row in p.bounds]
        d[str(seed)] = dict(keys=[B.pair_key(x) for x in p.optimization_pairs], lb=b[0], ub=b[1])
        S.DATA.mkdir(parents=True, exist_ok=True)
        CACHE.write_text(json.dumps(d))
    e = d[str(seed)]
    if keys is not None and list(keys) != e["keys"]:
        raise ValueError(f"keys differ for topology seed {seed}")
    return e["lb"], e["ub"]


def with_bounds(rec, seed):
    """Copy of an evaluator record with lb/ub filled in (no-op if present)."""
    if rec.get("lb") is not None or rec.get("best_x") is None:
        return rec
    lb, ub = bounds(seed, rec.get("keys"))
    return {**rec, "lb": lb, "ub": ub}

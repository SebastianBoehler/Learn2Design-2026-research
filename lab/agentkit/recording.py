"""Evaluation-recorder setting of lab runs (lab/atlas/recorder.py; project config `recorder`).

Each queue/run row carries `record` (bool). A recorded run executes a generated runner wrapper (lab/atlas/wrap.py)
that installs the recorder and then runs the same method; `inner_method_sha256` is the method's own hash. Scores pair
only runs with the same setting, because recorder overhead sits on the wall clock that horizons are read from:
`lab score` refuses a batch with mixed settings and never pairs it with BASE runs of the other setting. When an idea
batch records, `lab run submit` also queues a recorded BASE (i000) batch for any of its keys that lack one on that
cluster, stage and budget. Rows written before this field existed are unrecorded.
"""
from . import paths as P

CFG = dict(dict(default=False, every=16, reservoir=2048), **P.CFG.get("recorder", {}))


def default():
    return bool(CFG["default"])


def of(row):
    return bool(row.get("record", False))


def setting(rows):
    """The single recorder setting of a batch's rows; refuses a mix."""
    s = {of(r) for r in rows}
    if len(s) > 1:
        raise SystemExit("refused: this batch mixes recorded and unrecorded runs; pairs must share the recorder setting")
    return s.pop() if s else False


def wrap(method, kind):
    """(executed method path, executed kind) for a recorded run."""
    from lab.atlas import wrap as W
    return W.wrapper_for(method, kind, P.DATA / "atlas" / "wrappers", CFG["every"], CFG["reservoir"]), "runner"


def missing_base(batches, rows, stage, budget, cluster, withdrawn=frozenset()):
    """Keys of `rows` without a recorded BASE row (queued or submitted, not withdrawn) on this stage/budget/cluster."""
    have = set()
    for b, rs in batches.items():
        for r in rs:
            if (r["idea"] == "i000" and r["stage"] == stage and int(r["budget"]) == int(budget) and of(r)
                    and r.get("cluster", "galvani") == cluster and (r["batch"], r["key"]) not in withdrawn):
                have.add(r["key"])
    return [row for row in rows if row[0] not in have]

"""`lab atlas ...` subcommands (registered by lab/agentkit/__main__.py).

    lab atlas build [--no-compute] [--workers N]     ingest runs, compute missing endpoint physics on CPU, write sqlite
    lab atlas query topologies|basins|bands|timing|chains|cross [--case C] [--nbands N] [--min-budget S] [--campaign X]
    lab atlas sql "select ..."                       read-only SQL on atlas.sqlite (tables: see lab/atlas/store.py)
    lab atlas record-wrap --method FILE --out FILE   self-contained runner with the evaluation recorder (lab/atlas/recorder.py)
"""
import json
import sqlite3
from pathlib import Path

VIEWS = ("topologies", "basins", "bands", "timing", "chains", "cross")


def atlas_dir():
    from lab.agentkit import paths as P
    return P.DATA / "atlas"


def add_parser(sub):
    at = sub.add_parser("atlas", help="loss-landscape atlas across topologies").add_subparsers(dest="sub", required=True)
    b = at.add_parser("build")
    b.add_argument("--no-compute", action="store_true", help="skip CPU physics for new endpoints")
    b.add_argument("--workers", type=int)
    q = at.add_parser("query")
    q.add_argument("view", choices=VIEWS)
    q.add_argument("--case")
    q.add_argument("--nbands", type=int, default=5)
    q.add_argument("--min-budget", type=float, default=0)
    q.add_argument("--campaign")
    q.add_argument("--min-runs", type=int, default=5)
    at.add_parser("sql").add_argument("query")
    w = at.add_parser("record-wrap", help="write a runner-kind wrapper that records evaluations (default off)")
    w.add_argument("--method", required=True, help="search(ctx) module (the racing method)")
    w.add_argument("--out", required=True)


def dispatch(a):
    from . import views as V
    from . import views2 as V2
    d = atlas_dir()
    if a.sub == "build":
        from lab.agentkit import paths as P
        from . import store
        m = store.build(P.CAMPAIGN_DATA, d, compute=not a.no_compute, workers=a.workers)
        return m, "atlas built: " + ", ".join(f"{k} {v}" for k, v in m.items())
    if a.sub == "record-wrap":
        from . import wrap
        p = wrap.write(a.method, a.out)
        return dict(out=str(p)), (f"wrote {p}; submit with `lab run submit <idea> --kind runner --method {p}` "
                                  "(records to <out>.rec/; recording is off unless this wrapper is used)")
    con = V.connect(d)
    if a.sub == "sql":
        if not a.query.lstrip().lower().startswith(("select", "with", "pragma")):
            raise SystemExit("read-only: select/with/pragma only")
        ro = sqlite3.connect(f"file:{Path(d) / 'atlas.sqlite'}?mode=ro", uri=True)
        cur = ro.execute(a.query)
        cols = [c[0] for c in cur.description]
        rows = cur.fetchall()
        return [dict(zip(cols, r)) for r in rows], "\n".join(["\t".join(cols)] + ["\t".join(map(str, r))
                                                                                   for r in rows])
    kw = dict(min_budget=a.min_budget, campaign=a.campaign)
    meta = {k: json.loads(v) for k, v in con.execute("select key, value from meta")}
    head = (f"atlas built {meta.get('built_utc')}: {meta.get('standard_runs')} standard-objective runs on "
            f"{meta.get('topologies')} topologies, {meta.get('designs_with_physics')} with per-frequency physics\n")
    if a.view == "topologies":
        r = V.topologies(con, **kw)
        return r, head + V.text_topologies(r)
    if a.view == "basins":
        r = V.basins(con, a.case, **kw)
        return r, head + V.text_basins(r)
    if a.view == "bands":
        r = V2.bands(con, a.nbands)
        return r, head + V2.text_bands(r)
    if a.view == "timing":
        r = V2.timing(con, **kw)
        return r, head + V2.text_timing(r)
    if a.view == "chains":
        r = V2.chains(con, **kw)
        return r, head + V2.text_chains(r)
    r = V2.cross(con, min_runs=a.min_runs, **kw)
    return r, head + V2.text_cross(r)

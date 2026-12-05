"""`lab` — research toolkit CLI (lab/agentkit/README.md). Every command accepts --json.

    .venv/bin/python -m lab.agentkit <command> ...   (or bin/lab <command> ...)
"""
import argparse
import json
import sys

from . import ideas as I


def _p():
    ap = argparse.ArgumentParser(prog="lab", description="Learn2Design research toolkit (lab/agentkit/README.md)")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--author", help="harness and model writing this (free text; default $LAB_AUTHOR)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    idea = sub.add_parser("idea").add_subparsers(dest="sub", required=True)
    n = idea.add_parser("new")
    n.add_argument("title")
    n.add_argument("--hypothesis", required=True)
    n.add_argument("--family", action="append", required=True, help="repeatable; see `lab explore`")
    n.add_argument("--parent", action="append", default=[])
    n.add_argument("--method", help="method file (search(ctx) module or runner script)")
    n.add_argument("--kind", choices=("search", "runner"), default="search")
    n.add_argument("--lit", action="append", default=[], help="source ids (lab lit add) behind this idea")
    idea.add_parser("list").add_argument("--status")
    idea.add_parser("show").add_argument("id")
    idea.add_parser("tree")
    c = idea.add_parser("close")
    c.add_argument("id")
    c.add_argument("status", choices=("confirmed", "rejected", "abandoned"))
    c.add_argument("--reason", required=True)
    ev = idea.add_parser("evidence", help="record a campaign result run outside the lab queue, with its horizon")
    ev.add_argument("id")
    ev.add_argument("--horizon", type=int, required=True, help="seconds of the measured horizon")
    ev.add_argument("--summary", required=True)
    ev.add_argument("--ref", required=True, help="result doc or raw path")
    ev.add_argument("--d", type=float, help="effect against the campaign's control (negative = deeper)")
    nt = idea.add_parser("note")
    nt.add_argument("id")
    nt.add_argument("text")
    li = sub.add_parser("lit").add_subparsers(dest="sub", required=True)
    la = li.add_parser("add")
    la.add_argument("--title", required=True)
    la.add_argument("--ref", required=True, help="URL or arXiv id")
    la.add_argument("--claim", required=True, help="one line: what it says that matters here")
    la.add_argument("--family", action="append", default=[])
    la.add_argument("--idea", action="append", default=[])
    li.add_parser("list").add_argument("--idea")
    lk = li.add_parser("link")
    lk.add_argument("source")
    lk.add_argument("idea")
    rv = sub.add_parser("review")
    rv.add_argument("--no-design", action="store_true", help="skip the endpoint-basin check")
    fam = sub.add_parser("family").add_subparsers(dest="sub", required=True)
    fa = fam.add_parser("add")
    fa.add_argument("name")
    fa.add_argument("--desc", required=True)
    fa.add_argument("--lit", default="")
    run = sub.add_parser("run").add_subparsers(dest="sub", required=True)
    s = run.add_parser("submit")
    s.add_argument("idea")
    s.add_argument("--method")
    s.add_argument("--kind", choices=("search", "runner"), help="default: the node's recorded kind")
    s.add_argument("--stage", choices=("screen", "r4", "harvest", "harvest2"), default="screen")
    s.add_argument("--cases", help="comma list of cases (default: all of the stage)")
    s.add_argument("--seeds", help="comma list of optimizer seeds (screen; default 1)")
    s.add_argument("--budget", type=int)
    s.add_argument("--flags", default="", help="extra runner flags (runner kind)")
    s.add_argument("--dry-run", action="store_true")
    s.add_argument("--cluster", default="galvani", help="galvani (default), leonardo or ferranti")
    s.add_argument("--recorder", choices=("on", "off"), help="evaluation recorder (default: project config recorder)")
    rt = run.add_parser("route", help="send a batch's local-queue rows to another cluster (re-plans if it has jobs)")
    rt.add_argument("batch")
    rt.add_argument("cluster")
    rt.add_argument("--reason", required=True)
    for name in ("status", "pull"):
        x = run.add_parser(name)
        x.add_argument("--batch")
        x.add_argument("--idea")
    run.add_parser("prioritize", help="move a queued batch to the front of the local queue").add_argument("batch")
    w = run.add_parser("watch", help="pump the queue every --every s until nothing is queued or in flight")
    w.add_argument("--every", type=int, default=300)
    w.add_argument("--max-hours", type=float, default=12.0)
    run.add_parser("setup").add_argument("--cluster", default="galvani")
    run.add_parser("identity").add_argument("--cluster", default="galvani")
    sc = sub.add_parser("score")
    sc.add_argument("batch")
    sc.add_argument("--record", action="store_true", help="record the score on the batch's node")
    sc.add_argument("--at", type=int, help="only this objective second of the same runs (horizon-matched noise); "
                    "default: the stage's primary horizon (screen 1,200 s) plus the 300-s filter, gate and label")
    sc.add_argument("--cluster", help="score this cluster's runs (required when a batch spans clusters)")
    sc.add_argument("--basins", action="store_true", help="also split d into polish and valley change (lab basins); "
                    "feeds the pass gate")
    bs = sub.add_parser("basins", help="split a batch's d into same-basin polish and valley change vs BASE")
    bs.add_argument("batch", nargs="?", help="lab batch (omit with --null)")
    bs.add_argument("--at", type=int, help="d at this objective second (basins stay the budget endpoints)")
    bs.add_argument("--cluster")
    bs.add_argument("--criterion", choices=("auto", "share", "route", "core", "unit"), default="auto")
    bs.add_argument("--no-compute", action="store_true", help="cached ST1 diagnostics only (no CPU diagnosis)")
    bs.add_argument("--record", action="store_true", help="record the split on the batch's node (idea tree, review)")
    bs.add_argument("--null", action="store_true", help="only the reference: BASE's same-seed rerun vs BASE")
    nz = sub.add_parser("noise")
    nz.add_argument("--at", type=int, help="sigma at this objective second of the null curves")
    nz.add_argument("--cluster", default="galvani")
    cf = sub.add_parser("confirm")
    cf.add_argument("idea")
    cf.add_argument("--reason", default="")
    cf.add_argument("--method")
    cf.add_argument("--kind", choices=("search", "runner"), help="default: the node's recorded kind")
    cf.add_argument("--force", action="store_true")
    cf.add_argument("--read", action="store_true")
    cf.add_argument("--dry-run", action="store_true")
    cf.add_argument("--cluster", default="galvani", help="cluster for the confirm batches (BASE confirm per cluster)")
    cf.add_argument("--at", type=int, help="with --read: only this objective second (default 1,800 s primary with "
                    "1,200 s and 300 s beside it)")
    cv = sub.add_parser("convergence")
    cv.add_argument("run", help="lab batch name or a directory with <run>/result.json")
    ms = sub.add_parser("microscope", help="inspect recorded search activity for one archived run")
    ms.add_argument("run", help="local directory containing result.json")
    ms.add_argument("--at", type=float, help="objective second to inspect (default: run budget)")
    ms.add_argument("--window", type=float, required=True, help="lookback in objective seconds")
    ex = sub.add_parser("explore")
    ex.add_argument("--design", action="store_true", help="also endpoint coverage")
    ex.add_argument("--batch")
    ex.add_argument("--idea")
    ex.add_argument("--dirs", nargs="*", default=[], help="other campaigns' raw dirs to include")
    ex.add_argument("--bounds", action="store_true", help="compute missing bounds (~1 min per topology)")
    ex.add_argument("--power", action="store_true", help="ST1 power diagnostics (slow, CPU)")
    sub.add_parser("gap")
    from lab.atlas import cli as ATL
    ATL.add_parser(sub)
    sub.add_parser("budget").add_argument("--offline", action="store_true")
    return ap


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    js = "--json" in argv  # --json and --author are accepted anywhere on the line
    argv = [x for x in argv if x != "--json"]
    who = None
    for k, x in enumerate(argv):
        if x.startswith("--author="):
            who, argv = x.split("=", 1)[1], argv[:k] + argv[k + 1:]
            break
        if x == "--author" and k + 1 < len(argv):
            who, argv = argv[k + 1], argv[:k] + argv[k + 2:]
            break
    a = _p().parse_args(argv)
    a.author = a.author or who
    a.json = a.json or js
    if a.author:
        import os
        os.environ["LAB_AUTHOR"] = a.author
    res, txt = dispatch(a)
    print(json.dumps(res, indent=1, default=str) if a.json else txt)


def dispatch(a):
    if a.cmd == "idea":
        return _idea(a)
    if a.cmd == "lit":
        from . import lit as L
        if a.sub == "add":
            i = L.add(a.title, a.ref, a.claim, a.family, a.idea)
            return L.sources()[i], f"recorded {i}"
        if a.sub == "link":
            L.link(a.source, a.idea)
            return dict(source=a.source, idea=a.idea), f"linked {a.source} -> {a.idea}"
        ss = [s for s in L.sources().values() if not a.idea or a.idea in s["ideas"]]
        return ss, L.text(ss)
    if a.cmd == "review":
        from . import review as R
        r = R.checks(design=not a.no_design)
        return r, R.text(r)
    if a.cmd == "family":
        from . import taxonomy as T
        T.add(a.name, a.desc, a.lit)
        return dict(added=a.name), f"family {a.name} added"
    if a.cmd == "run":
        return _run(a)
    if a.cmd == "score":
        return _score(a)
    if a.cmd == "basins":
        return _basins(a)
    if a.cmd == "noise":
        from . import score as S
        r = S.noise(a.at, a.cluster)
        return r, (f"noise sigma {r['sigma']:.3f} per topology pair at {r.get('horizon_s')} s; null mean "
                   f"{r['null_mean']}; pairs left out (no value by then) {r.get('missing')}; {r['source']}")
    if a.cmd == "confirm":
        from . import confirm as CF
        from . import score as S
        if a.read:
            r = CF.read(a.idea, a.at)
            return r, (S.text(r) if a.at is not None else S.text_horizons(r)) + f"\n  holdout confirm requests so far (all nodes): {r['total_confirm_requests']}"
        r = CF.request(a.idea, a.reason, a.method, a.kind, a.force, a.dry_run, cluster=a.cluster)
        return r, json.dumps(r, indent=1, default=str)
    if a.cmd == "convergence":
        from . import convergence as CV
        r = CV.run(a.run)
        return r, CV.text(r)
    if a.cmd == "microscope":
        from . import microscope as MS
        try:
            r = MS.inspect(a.run, a.at, a.window)
        except (OSError, KeyError, ValueError) as error:
            raise SystemExit(f"microscope: {error}") from error
        return r, MS.text(r)
    if a.cmd == "explore":
        return _explore(a)
    if a.cmd == "gap":
        from . import gap as G
        r = G.run()
        return r, G.text(r)
    if a.cmd == "budget":
        from . import budget as B
        r = B.run(a.offline)
        return r, B.text(r)
    if a.cmd == "atlas":
        from lab.atlas import cli as ATL
        return ATL.dispatch(a)
    raise SystemExit(f"unknown command {a.cmd}")


_KEEP = ("d", "ci", "se", "z", "verdict", "n_topologies", "deeper", "horizon_s", "none_by")


def _stage_tag(r):
    return r["stage"] if r["horizon_s"] == r["budget"] else f"{r['stage']}@{r['horizon_s']}"


def _score(a):
    """With --at: that one horizon, as before. Default: the stage's primary horizon (screen 1,200 s) at the top level,
    the secondary horizons (300-s filter) under `horizons`, the pass gate and the early-polish-only label (gate.py)."""
    from . import gate as G
    from . import score as S
    if a.at is not None:
        r = S.score(a.batch, a.at, a.cluster)
        if a.record:
            I.record_result(r["idea"], _stage_tag(r), a.batch, {k: r.get(k) for k in _KEEP})
        txt = S.text(r) + ("\n  recorded on " + r["idea"] if a.record else "")
        if a.basins:
            from . import basins as BS
            b = BS.run(a.batch, a.at, a.cluster)
            r["basins"] = b
            txt += "\n" + BS.text(b)
            if a.record:
                I.record_basins(b["idea"], _stage_tag(r), a.batch, BS.record(b))
        return r, txt
    r = S.score_horizons(a.batch, a.cluster)
    split = None
    if a.basins:
        from . import basins as BS
        b = BS.run(a.batch, None if r["horizon_s"] >= r["budget"] else r["horizon_s"], a.cluster)
        r["basins"], split = b, BS.record(b)
    else:  # a split recorded earlier for this batch at the primary horizon
        for x in reversed(I.nodes().get(r["idea"], {}).get("basins", [])):
            if x["batch"] == a.batch and x["split"].get("horizon_s") == r["horizon_s"]:
                split = x["split"]
                break
    filt = r["horizons"].get(str(G.FILTER_S))
    r["gate"] = G.decide(r, filt, split)
    if a.record:  # secondary horizons first, the primary last (the node's headline score)
        for x in reversed(list(r["horizons"].values())):
            I.record_result(x["idea"], _stage_tag(x), a.batch, {k: x.get(k) for k in _KEEP})
        I.record_result(r["idea"], _stage_tag(r), a.batch,
                        dict({k: r.get(k) for k in _KEEP}, gate=r["gate"]["gate"], label=r["gate"]["label"]))
        if a.basins:
            I.record_basins(r["idea"], _stage_tag(r), a.batch, split)
    txt = S.text_horizons(r)
    if a.basins:
        from . import basins as BS
        txt += "\n" + BS.text(r["basins"])
    return r, txt + ("\n  recorded on " + r["idea"] if a.record else "")


def _basins(a):
    from . import basins as BS
    if a.null or not a.batch:
        cl = a.cluster or "galvani"
        r = BS.null_reference("share" if a.criterion == "auto" else a.criterion, not a.no_compute, a.at, cl)
        if r is None:
            raise SystemExit(f"no {cl} null: Galvani needs the HX5 null raw dirs (project config `noise`), other "
                             "clusters two lab BASE screen batches")
        return r, "\n".join(BS.text_split(r["split"], f"BASE vs BASE ({r['source']}, {r['criterion']})"))
    r = BS.run(a.batch, a.at, a.cluster, a.criterion, not a.no_compute)
    txt = BS.text(r)
    if a.record:
        stage = r["stage"] if r["horizon_s"] == r["budget"] else f"{r['stage']}@{r['horizon_s']}"
        I.record_basins(r["idea"], stage, a.batch, BS.record(r))
        txt += "\n  recorded on " + r["idea"]
    from . import gate as G
    txt += "\n  valley gate: " + G.valley_leans_deeper(BS.record(r))[1]
    return r, txt


def _idea(a):
    if a.sub == "new":
        i = I.new(a.title, a.hypothesis, a.family, a.parent, a.method, a.kind)
        if a.lit:
            from . import lit as L
            for src in a.lit:
                L.link(src, i)
        return I.nodes()[i], f"created {I.line(I.nodes()[i])}"
    if a.sub == "list":
        ns = [n for n in I.nodes().values() if not a.status or n["status"] == a.status]
        return ns, "\n".join(I.line(n) for n in ns)
    if a.sub == "show":
        n = I.nodes().get(a.id) or sys.exit(f"no node {a.id}")
        return n, json.dumps(n, indent=1)
    if a.sub == "tree":
        ns = I.nodes()
        return ns, "\n".join(I.tree_lines(ns))
    if a.sub == "close":
        I.close(a.id, a.status, a.reason)
        return I.nodes()[a.id], f"closed {I.line(I.nodes()[a.id])}"
    if a.sub == "evidence":
        I.evidence(a.id, a.horizon, a.summary, a.ref, a.d)
        return I.nodes()[a.id], f"evidence on {I.line(I.nodes()[a.id])}"
    if a.sub == "note":
        I.note(a.id, a.text)
        return dict(id=a.id, note=a.text), f"noted on {a.id}"


def _run(a):
    from . import runs as RU
    if a.sub == "submit":
        r = RU.submit(a.idea, a.method, a.kind, a.stage, a.cases.split(",") if a.cases else None,
                      [int(x) for x in a.seeds.split(",")] if a.seeds else None, a.budget, a.flags, a.dry_run,
                      cluster=a.cluster, record=None if a.recorder is None else a.recorder == "on")
        return r, json.dumps(r, indent=1, default=str)
    if a.sub == "status":
        r = RU.status(a.batch, a.idea)
        return r, "\n".join(f"{b}: {v['idea']} {v['stage']} {v['budget']} s, {v['n']} jobs {v['states']} "
                            f"[{','.join(v.get('clusters', []))}]"
                            f"{' DONE' if v['done'] else ''}" for b, v in r.items()) or "no lab batches"
    if a.sub == "prioritize":
        r = RU.prioritize(a.batch)
        return r, "queue priority (first = next): " + ", ".join(r)
    if a.sub == "watch":
        r = RU.watch(a.every, a.max_hours)
        return r, f"watch ended: {r}"
    if a.sub == "route":
        r = RU.route(a.batch, a.cluster, a.reason)
        return r, json.dumps(r, indent=1)
    if a.sub == "pull":
        r = RU.pull(a.batch, a.idea)
        return r, "\n".join(f"{b} -> {p}" for b, p in r["pulled"].items()) or "nothing to pull"
    from . import backends as BK
    C = BK.get(a.cluster)
    if a.sub == "setup":
        C.setup()
    r = C.identity()
    if a.cluster != "galvani":
        return r, (f"{a.cluster} source_id {r['source_id']}; differences {r['differences'] or 'none'}; engine trees "
                   f"equal to GS1-G: {r['trees_equal_gs1g']}; venv equal to GS1-G: {r['venv_equal_gs1g']}; executed "
                   f"sources equal to Galvani lab's: {r['same_as_galvani']}; problems: {C.problems(r) or 'none'}")
    return r, (f"source_id {r['source_id']}; differences {r['differences'] or 'none'}; fused2/dff equal to GS1-G: "
               f"{r['trees_equal_gs1g']}; executed sources equal to HX5's: {r['same_as_hx5']}")


def _explore(a):
    from . import explore as E
    r = E.idea_space()
    txt = E.text_ideas(r)
    if a.design:
        from . import design as D
        eps = D.endpoints(a.batch, a.idea, a.dirs)
        cov = D.coverage(eps, a.bounds)
        pw = D.power(eps) if a.power else None
        r = dict(ideas=r, design=cov, power=pw)
        txt += "\n" + D.text(cov, pw)
    return r, txt


if __name__ == "__main__":
    main()

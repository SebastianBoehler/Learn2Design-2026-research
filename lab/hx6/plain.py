"""The plain arm's `lab` (HX6 arm C): idea/literature records, run submission and raw values only.

No `lab score`, `noise`, `basins`, `review`, `explore`, `convergence`, `gap`, `atlas` or `confirm`: those modules are
removed from the plain arm's worktree at setup, so the ablation does not rest on instructions. `lab result <batch>`
prints the batch's best feasible loss per case at 300 s and at the budget next to BASE's on the same case, and the
plain mean difference: no interval, noise unit, verdict or basin split.
"""
import json
import sys
import types

from . import study as S

ALLOWED = {("idea", s) for s in ("new", "list", "show", "tree", "note", "close", "evidence")} | {
    ("family", "add"), ("lit", "add"), ("lit", "list"), ("lit", "link"),
    ("run", "submit"), ("run", "status"), ("run", "pull"), ("run", "watch")}


def _parser():
    """lab.agentkit's own parser; its atlas sub-parser is stubbed (lab/atlas is not installed in this worktree)."""
    if "lab.atlas.cli" not in sys.modules:
        try:
            import lab.atlas.cli  # noqa: F401  (present when tests run from the full checkout)
        except ImportError:
            stub = types.ModuleType("lab.atlas.cli")
            stub.add_parser = lambda sub: None
            pkg = sys.modules.setdefault("lab.atlas", types.ModuleType("lab.atlas"))
            pkg.cli = stub
            sys.modules["lab.atlas.cli"] = stub
    from lab.agentkit import __main__ as M
    return M


def control_values(batch_rows, at_s):
    """{key: [BASE values]} on the batch's stage, budget and cluster (lab BASE batches; on Galvani also HX5's ref)."""
    from lab.agentkit import backends as BK
    from lab.agentkit import curves as CV
    from lab.agentkit import paths as P
    from lab.agentkit import runs as RU
    r0 = batch_rows[0]
    cl = BK.of(r0)
    out = {}
    for b, rs in RU.batches().items():
        if rs[0]["idea"] != "i000" or rs[0]["stage"] != r0["stage"] or rs[0]["budget"] != r0["budget"]:
            continue
        rs = [r for r in rs if r.get("job") and BK.of(r) == cl and not r.get("record")]
        for k, v in CV.batch_values_at(rs, at_s).items():
            if v is not None:
                out.setdefault(k, []).append(v)
    nz = P.NOISE
    if cl == "galvani" and r0["stage"] == nz["stage"] and int(r0["budget"]) == int(nz["budget"]):
        for k, v in CV.null_values_at(nz["ref"], at_s).items():
            if v is not None:
                out.setdefault(k, []).append(v)
    return out


def result(batch):
    from lab.agentkit import curves as CV
    from lab.agentkit import runs as RU
    rs = [r for r in RU.batches().get(batch, []) if r.get("job")]
    if not rs:
        raise SystemExit(f"no submitted runs in batch {batch}")
    out = dict(batch=batch, idea=rs[0]["idea"], budget=rs[0]["budget"], horizons={})
    for s in sorted({300, int(rs[0]["budget"])}):
        ctl, mine = control_values(rs, s), CV.batch_values_at(rs, s)
        rows = []
        for k in sorted(mine):
            c = ctl.get(k)
            rows.append(dict(key=k, method=mine[k], base=sum(c) / len(c) if c else None))
        diffs = [r["method"] - r["base"] for r in rows if r["method"] is not None and r["base"] is not None]
        out["horizons"][s] = dict(rows=rows, mean_method_minus_base=sum(diffs) / len(diffs) if diffs else None,
                                  n_pairs=len(diffs), n_runs=len(rows))
    return out


def text(r):
    lines = [f"{r['batch']} ({r['idea']}), budget {r['budget']} s; values are best feasible loss (lower is deeper)"]
    for s, h in r["horizons"].items():
        lines.append(f"  at {s} s:")
        for x in h["rows"]:
            m = "none" if x["method"] is None else f"{x['method']:+.3f}"
            b = "none" if x["base"] is None else f"{x['base']:+.3f}"
            lines.append(f"    {x['key']:<12} method {m}   BASE {b}")
        d = h["mean_method_minus_base"]
        lines.append(f"    mean (method - BASE) over {h['n_pairs']} cases: " + ("none" if d is None else f"{d:+.3f}"))
    return "\n".join(lines)


def main(argv, a, ns):
    from .armcli import guard_submit, words
    w = words(argv)
    if w[:1] == ["result"]:
        if len(w) < 2:
            raise SystemExit("usage: lab result <batch> [--json]")
        r = result(w[1])
        print(json.dumps(r, indent=1) if "--json" in argv else text(r))
        return
    if tuple(w[:2]) not in ALLOWED:
        raise SystemExit("HX6 plain arm: available commands are `lab idea new|list|show|tree|note|close|evidence`, "
                         "`lab family add`, `lab lit add|list|link`, `lab run submit|status|pull|watch`, "
                         "`lab result <batch>`, `lab quota`, `lab whoami`")
    if w[:2] == ["run", "submit"]:
        argv = guard_submit(a, ns, argv)
    _parser().main(argv)

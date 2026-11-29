"""`lab explore`: coverage of the idea space (method families in the tree) and the design space (endpoints).

Idea space: nodes, depth, statuses, A100-h and best screen score per family; families with at most one node are
flagged with the repository's prior work and literature pointers; a warning when one family holds most nodes or the
recent nodes all share one family (the recurring failure mode: refining one narrow idea); warnings are lab review's.
Design space (lab/agentkit/design.py): endpoint distances and basins per topology, power-route families (ST1).
"""
import json

from . import ideas as I
from . import paths as P
from . import runs as RU
from . import lit as L
from . import review as R
from . import taxonomy as T


def idea_space():
    ns = [n for n in I.nodes().values() if n["id"] != "i000"]
    led = json.loads(P.LEDGER.read_text()) if P.LEDGER.exists() else {}
    idea_of = {r["job"]: r["idea"] for r in RU.registry()}
    gpu = {}
    for j, v in led.items():
        gpu[idea_of.get(j)] = gpu.get(idea_of.get(j), 0.0) + v.get("a100_h", 0.0)
    allns = I.nodes()
    fams = {}
    for name, f in T.known().items():
        mine = [n for n in ns if name in n["families"]]
        scr = [s["d"] for n in mine for s in [I.last_score(n, "screen")] if s and s.get("d") is not None]
        fams[name] = dict(nodes=len(mine), statuses={s: sum(n["status"] == s for n in mine) for s in I.STATUSES
                                                     if any(n["status"] == s for n in mine)},
                          max_depth=max((I.depth(allns, n["id"]) for n in mine), default=0),
                          a100_h=round(sum(gpu.get(n["id"], 0.0) for n in mine), 2),
                          best_screen_d=min(scr) if scr else None, prior=f.get("prior", ""), lit_dirs=f.get("lit", ""),
                          desc=f.get("desc", ""))
    lit = L.by_family()
    for k in fams:
        fams[k]["lit"] = len(lit.get(k, []))
    under = sorted(k for k, v in fams.items() if v["nodes"] <= 1)
    warn = [f"[{k}] {v}" for k, v in R.checks(design=False)["warnings"].items()]
    return dict(n_nodes=len(ns), families=fams, under_explored=under, warnings=warn)


def text_ideas(r):
    lines = [f"idea space: {r['n_nodes']} nodes besides BASE"]
    lines.append(f"{'family':<20}{'nodes':>6}{'depth':>6}{'A100-h':>8}{'best d':>8}{'lit':>5}  statuses")
    for k, v in sorted(r["families"].items(), key=lambda kv: -kv[1]["nodes"]):
        bd = f"{v['best_screen_d']:+.3f}" if v["best_screen_d"] is not None else "-"
        lines.append(f"{k:<20}{v['nodes']:>6}{v['max_depth']:>6}{v['a100_h']:>8.1f}{bd:>8}{v['lit']:>5}  "
                     f"{v['statuses'] or '-'}")
    nolit = [k for k, v in r["families"].items() if not v["lit"]]
    lines.append(f"families without a recorded source: {nolit or 'none'}")
    lines.append("under-explored here (<= 1 node), with prior repository work and literature directions:")
    for k in r["under_explored"]:
        f = r["families"][k]
        lines.append(f"  {k}: prior {f['prior']}; directions: {f['lit_dirs']}; sources recorded: {f['lit']}")
    lines += [f"WARNING: {w}" for w in r["warnings"]]
    return "\n".join(lines)

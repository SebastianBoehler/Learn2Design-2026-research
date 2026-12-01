"""`lab review`: advisory anti-narrowing checks over the tree, runs and endpoints, with a diverge/deepen recommendation.

Failure modes from the challenge (docs/agents/research-approach.md): testing variants of one incumbent (Sep 10 - Oct 6),
chasing 0.02-0.10 differences against 0.10-0.15 pair noise, judging a child against its incumbent instead of the fixed
control, rejecting four-hour families on short screens, and endpoints that keep landing in the same basins. Warnings
only; the hard limits are the cluster caps and the confirm/holdout limits.
"""
from . import gate as G
from . import ideas as I
from . import lit as L
from . import paths as P
from . import runs as RU
from . import score as S
from . import taxonomy as T

N_RECENT = 5
SHORT = 1800
# Families that only re-rank, prune or reschedule what the starts already hold. GX1 (C58, PE, SPLIT), lab valleypick
# and shapepick all ended level at 1,200 s or 4 h: the 4-h gap to the leaders (~0.24) is a design-family problem
# (ST1, PB1, DX1), so selection and schedule tweaks alone are not expected to close it.
SELECTION_SCHEDULE = {"population-racing", "local-refinement", "restarts-portfolio", "multi-fidelity"}


def _ancestors(ns, i, seen=()):
    out = set()
    for p in ns[i]["parents"]:
        if p in ns and p not in seen and p != "i000":
            out |= {p} | _ancestors(ns, p, (*seen, i))
    return out


def _screen(n):
    """The node's latest screen score at the primary horizon (1,200 s)."""
    s = G.score_at(n, "screen", G.primary_s("screen", P.STAGES["screen"]["budget"]))
    return s if s and s.get("d") is not None else None


def checks(design=True):
    ns = I.nodes()
    mine = sorted((n for n in ns.values() if n["id"] != "i000"), key=lambda n: n["created"])
    nz = S.noise()
    se12 = nz["sigma"] / 12 ** 0.5
    w = {}
    recent = mine[-N_RECENT:]
    if len(recent) == N_RECENT:
        common = set.intersection(*[_ancestors(ns, n["id"]) | ({n["id"]} if n is recent[0] else set())
                                    for n in recent])
        if common:
            w["tunnelling"] = (f"the last {N_RECENT} nodes all descend from {sorted(common)}: variants of one "
                               "incumbent (our Sep 10 - Oct 6 failure mode)")
        fam = set.intersection(*[set(n["families"]) for n in recent])
        if fam:
            w["one-family"] = f"the last {N_RECENT} nodes all carry family {sorted(fam)}"
        if all(set(n["families"]) <= SELECTION_SCHEDULE for n in recent):
            w["selection-schedule-only"] = (
                f"the last {N_RECENT} nodes only select, prune or reschedule ({sorted(SELECTION_SCHEDULE)}); GX1, "
                "valleypick and shapepick ended level at 1,200 s / 4 h, and the ~0.24 4-h gap to the leaders is a "
                "design-family problem (ST1, PB1, DX1): change starts or structure")
    within = [n for n in mine if _screen(n) and _screen(n).get("verdict") == "within noise"]
    chased = [n["id"] for n in within if any(n["id"] in m["parents"] for m in mine)]
    if chased:
        w["noise-chasing"] = (f"lineages continued from within-noise screens: {chased}; the screen noise SE is "
                              f"{se12:.3f} (sigma {nz['sigma']:.3f} per pair), effects below ~{2 * se12:.2f} are unresolved")
    inc = []
    for n in mine:
        s = _screen(n)
        for p in n["parents"]:
            ps = _screen(ns[p]) if p in ns and p != "i000" else None
            if s and ps and abs(s["d"] - ps["d"]) < 2 * (s.get("se") or se12) and s["d"] < ps["d"]:
                inc.append(f"{n['id']} vs {p} ({s['d'] - ps['d']:+.3f})")
    words = [n["id"] for n in mine if any(k in (n["hypothesis"] + " ".join(n.get("notes", []))).lower()
                                          for k in ("than parent", "vs parent", "than the incumbent", "vs incumbent"))]
    if inc or words:
        w["incumbent-comparison"] = ("judge against BASE (the fixed control, what `lab score` uses), not the parent: "
                                     f"child-parent gains within noise {inc or '-'}; wording in {words or '-'}")
    fam = families(ns, mine)
    top = max(fam, key=lambda f: fam[f]["nodes"])
    if len(mine) >= 4 and fam[top]["nodes"] / len(mine) > 0.5:
        w["concentration"] = f"{fam[top]['nodes']}/{len(mine)} nodes carry family '{top}'"
    never = [f for f, v in fam.items() if v["nodes"] == 0]
    short = [f for f, v in fam.items() if v["nodes"] and v["max_budget"] is not None and v["max_budget"] <= SHORT
             and v["rejected"]]
    if never:
        w["untried-families"] = f"never tried: {never}"
    if short:
        w["short-horizon-rejections"] = (f"rejected only at <= {SHORT} s: {short}; a short screen does not reject a "
                                         "four-hour family (rerun its best node at --stage r4)")
    nolit = [f for f, v in fam.items() if v["nodes"] and not v["lit"]]
    if nolit:
        w["no-literature"] = f"families with nodes but no recorded source: {nolit} (lab lit add)"
    col = collapse() if design else None
    if col and col["ratio"] is not None and col["ratio"] < 0.5:
        w["basin-collapse"] = (f"lab endpoints share basins: {col['basins']} basins for {col['endpoints']} endpoints "
                               f"on {col['topologies']} topologies (ratio {col['ratio']:.2f})")
    early = [f"{n['id']} ({_d(G.score_at(n, 'screen', G.FILTER_S))} at {G.FILTER_S} s, {_d(_screen(n))} at "
             f"{G.primary_s('screen', P.STAGES['screen']['budget'])} s)"
             for n in mine if G.node(n)["label"] == "early-polish-only"]
    if early:
        w["early-polish-only"] = ("deeper beyond noise at the 300-s filter but not at 1,200 s: faster routes into the "
                                  "same valleys, not better global search (HX6 block 1, b10x, fastrung, split, "
                                  "valleypick): " + "; ".join(early))
    notes, mostly_polish = polish_checks(mine)
    if mostly_polish:
        w["gain-mostly-polish"] = ("depth gains carried mostly by same-basin pairs (polish of BASE's valley, not "
                                   "global search): " + "; ".join(mostly_polish))
    return dict(warnings=w, notes=notes, families=fam, noise=nz, collapse=col, n_nodes=len(mine),
                recommendation=recommend(w, mine, fam, se12))


def _d(s):
    return "-" if not s or s.get("d") is None else f"d {s['d']:+.3f}"


def polish_checks(mine):
    """From each node's latest recorded split (lab basins --record): which part carries a gain (d < 0)."""
    notes, polish = [], []
    for n in mine:
        b = I.last_basins(n)
        if not b or b.get("d") is None or b["d"] >= 0 or b.get("polish") is None:
            continue
        lo, hi = (b.get("ci") or {}).get("polish_fraction") or [None, None]
        ci = f", CI {lo:.0%} to {hi:.0%}" if lo is not None else ""
        nul = f"; BASE null same-basin share {b['null_share_same']:.0%}" if b.get("null_share_same") is not None else ""
        part = (f"polish share of the gain {b['polish_fraction']:.0%}{ci}" if b["polish"] <= 0 and b["valley"] <= 0
                else "valley changes cost depth" if b["valley"] > 0 else "polish costs depth")
        msg = (f"{n['id']} d {b['d']:+.3f} at {b.get('horizon_s')} s = polish {b['polish']:+.3f} + valley change {b['valley']:+.3f} "
               f"({part}; same basin on {b['n_same']}/{b['n_pairs']} "
               f"pairs, {b['criterion']}{nul})")
        (polish if b["polish"] < b["valley"] else notes).append(msg)
    return [f"valley change carries the gain: {m}" for m in notes], polish


def families(ns, mine):
    rows = RU.batches()
    budgets = {}
    for rs in rows.values():
        budgets.setdefault(rs[0]["idea"], []).append(rs[0]["budget"])
    lit = L.by_family()
    out = {}
    for f in T.known():
        fn = [n for n in mine if f in n["families"]]
        b = [x for n in fn for x in budgets.get(n["id"], [])] + \
            [e["horizon_s"] for n in fn for e in n.get("evidence", [])]
        out[f] = dict(nodes=len(fn), max_budget=max(b) if b else None, rejected=sum(n["status"] == "rejected" for n in fn),
                      lit=len(lit.get(f, [])))
    return out


def collapse():
    """Endpoint basins of lab runs (BASE excluded): power-route basins where ST1 diagnostics are cached (unit-space
    basins never merge at the screen, every endpoint is its own), else unit-space basins with cached bounds."""
    from . import design as D
    eps = [e for e in D.endpoints() if "-i000-" not in e["label"].split("/")[0]]
    if not eps:
        return None
    rows = [r for r in D.route_basins(eps).values() if r["n"] >= 3]
    how = "power route"
    if not rows:
        cov = D.coverage(eps, compute_bounds=False)
        rows, how = [r for r in cov.values() if "n_basins" in r and r["n"] >= 3], "unit distance"
    if not rows:
        return dict(ratio=None, note="fewer than 3 lab endpoints with cached diagnostics or bounds per topology")
    e, b = sum(r["n"] for r in rows), sum(r["n_basins"] for r in rows)
    return dict(ratio=b / e, endpoints=e, basins=b, topologies=len(rows), by=how)


def recommend(w, mine, fam, se12):
    open_deep = [n["id"] for n in mine if n["status"] in I.OPEN and G.node(n)["gate"] == "pass"]
    pending = [n["id"] for n in mine if n["status"] in I.OPEN and G.node(n)["gate"] == "pending"]
    diverge = any(k in w for k in ("tunnelling", "one-family", "concentration", "noise-chasing",
                                   "basin-collapse", "early-polish-only", "selection-schedule-only")) or \
        (len(mine) >= 4 and sum(v["nodes"] > 0 for v in fam.values()) < 3)
    target = sorted((f for f, v in fam.items() if v["nodes"] == 0), key=lambda f: -fam[f]["lit"])[:3]
    out = []
    if open_deep:
        out.append(f"DEEPEN {open_deep}: pass the 1,200-s gate; next is `lab confirm` (fresh set 4, 1,800 s); four "
                   "hours (--stage r4) only for finalists after a read confirm, with two draws per case")
    if pending:
        out.append(f"CHECK {pending}: level at 1,200 s; run `lab basins <batch> --record` to see whether their valley "
                   "changes lean deeper beyond the null (the second way through the gate)")
    if diverge or not open_deep:
        out.append("DIVERGE: draft a new node in an untried family " + (f"(e.g. {target}); " if target else "; ") +
                   "prefer ideas that change starts or structure over selection and schedule tweaks; research its "
                   "literature first and record it with `lab lit add`")
    return out


def text(r):
    lines = [f"review: {r['n_nodes']} nodes; noise sigma {r['noise']['sigma']:.3f} per pair ({r['noise']['source']})",
             f"{'family':<20}{'nodes':>6}{'max s':>8}{'rej':>5}{'lit':>5}"]
    for f, v in sorted(r["families"].items(), key=lambda kv: -kv[1]["nodes"]):
        lines.append(f"{f:<20}{v['nodes']:>6}{v['max_budget'] or '-':>8}{v['rejected']:>5}{v['lit']:>5}")
    if r["collapse"]:
        lines.append(f"endpoint basins: {r['collapse']}")
    lines += [f"NOTE: {x}" for x in r.get("notes", [])]
    lines += [f"WARNING [{k}]: {v}" for k, v in r["warnings"].items()] or ["no warnings"]
    lines += [f"RECOMMENDATION: {x}" for x in r["recommendation"]]
    return "\n".join(lines)

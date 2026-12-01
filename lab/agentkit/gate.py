"""Score horizons and the idea pass gate (owner decision, December 1, 2026).

Screening on the 300-s read made agents (HX6 block 1) and our own lab work find faster routes into the same valleys:
dozens of ideas were deeper at 300 s and level by 1,200 s and at 4 h. So:

* Primary horizon per stage (project config `score.primary_s`): screen 1,200 s, confirm 1,800 s, r4 14,400 s, never
  past the batch's budget. The 300-s read stays as a cheap first filter and is reported next to it (`score.also_s`).
* Pass gate (advisory in `lab score` and `lab review`, enforced by `lab confirm`):
  - pass  : deeper than BASE beyond noise at the primary horizon; or
  - pass  : not shallower beyond noise there AND the recorded `lab basins` split at that horizon has its valley-change
            component below zero beyond the on-cluster BASE-rerun null (its CI upper bound < 0 and its estimate below
            the null's valley-change CI);
  - pending: level at the primary horizon and no basins split recorded at it yet;
  - fail  : otherwise.
* Label `early-polish-only`: deeper beyond noise at the 300-s filter but not at the primary horizon. Those gains are
  faster routes into the same valleys, not better global search.
"""
from . import paths as P

_DEF = dict(primary_s=dict(screen=1200, confirm=1800, r4=14400),
            also_s=dict(screen=[300], confirm=[1200, 300], r4=[3600, 900]), filter_s=300)
CFG = {**_DEF, **{k: v for k, v in P.CFG.get("score", {}).items() if not k.startswith("_")}}
FILTER_S = int(CFG["filter_s"])
DEEPER, SHALLOWER, LEVEL = "deeper than BASE beyond noise", "shallower than BASE beyond noise", "within noise"


def primary_s(stage, budget):
    st = stage.split("@")[0]
    return int(min(int(budget), int(CFG["primary_s"].get(st, budget))))


def also_s(stage, budget):
    """Secondary horizons, longest first, each below the primary horizon."""
    p = primary_s(stage, budget)
    return sorted({int(s) for s in CFG["also_s"].get(stage.split("@")[0], [FILTER_S]) if int(s) < p}, reverse=True)


def valley_leans_deeper(split):
    """(bool or None, reason) from a basins record: valley-change component below zero beyond the null."""
    if not split or split.get("valley") is None:
        return None, "no basins split recorded at this horizon (`lab basins <batch> --record`)"
    lo, hi = ((split.get("ci") or {}).get("valley") or [None, None])
    if hi is None:
        return None, "basins split has no CI (one topology)"
    nlo = (split.get("null_valley_ci") or [None, None])[0]
    if split.get("null_valley") is None and nlo is None:
        return None, "basins split has no on-cluster null for the valley component (re-run `lab basins --record`)"
    ok = hi < 0 and (nlo is None or split["valley"] < nlo)
    ref = f"null valley {split.get('null_valley'):+.3f}" if split.get("null_valley") is not None else "null"
    ref += f", null CI lower {nlo:+.3f}" if nlo is not None else ""
    return ok, (f"valley change {split['valley']:+.3f} [{lo:+.3f}, {hi:+.3f}] vs {ref}: "
                + ("leans deeper beyond the null" if ok else "not deeper beyond the null"))


def decide(primary, filt=None, split=None):
    """Gate and label from a primary-horizon score, the 300-s filter score and a basins record at the primary horizon.
    Scores are dicts with d, verdict, horizon_s (as `lab score` returns or records them)."""
    out = dict(gate=None, why="", label=None, primary_s=(primary or {}).get("horizon_s"))
    if filt and filt.get("verdict") == DEEPER and (not primary or primary.get("verdict") != DEEPER):
        out["label"] = "early-polish-only"
    if not primary or primary.get("d") is None:
        out.update(gate="none", why="no score at the primary horizon")
        return out
    h = primary.get("horizon_s")
    v = primary.get("verdict")
    if v == DEEPER:
        out.update(gate="pass", why=f"deeper than BASE beyond noise at {h} s")
    elif v == SHALLOWER:
        out.update(gate="fail", why=f"shallower than BASE beyond noise at {h} s")
    else:
        ok, why = valley_leans_deeper(split)
        out.update(gate={True: "pass", False: "fail", None: "pending"}[ok], why=f"level at {h} s; {why}")
    return out


def text(g, filt=None):
    lines = []
    if filt and filt.get("d") is not None:
        lines.append(f"  filter at {filt['horizon_s']} s (cheap first read, not the judge): d = {filt['d']:+.3f}, "
                     f"{filt['verdict']}")
    if g.get("label") == "early-polish-only":
        lines.append(f"  LABEL early-polish-only: deeper at {FILTER_S} s but not at {g['primary_s']} s - a faster "
                     "route into the same valleys, not better global search")
    if g.get("gate"):
        lines.append(f"  GATE {g['gate'].upper()}: {g['why']}")
    return lines


def score_at(n, stage, h):
    """Latest recorded score of node n for stage at horizon h (old records without horizon_s: the stage budget)."""
    bud = int(P.STAGES.get(stage, {}).get("budget", h))
    for r in reversed(n.get("results", [])):
        st, _, at = r["stage"].partition("@")
        if st != stage:
            continue
        hz = int(r["score"].get("horizon_s") or (at or bud))
        if hz == h:
            return dict(r["score"], horizon_s=hz)
    return None


def basins_at(n, stage, h):
    bud = int(P.STAGES.get(stage, {}).get("budget", h))
    for b in reversed(n.get("basins", [])):
        st, _, at = b["stage"].partition("@")
        if st == stage and int(b["split"].get("horizon_s") or (at or bud)) == h:
            return b["split"]
    return None


def node(n, stage="screen"):
    """Gate of an idea node from its recorded scores and basins (stage's primary horizon at the stage budget)."""
    bud = int(P.STAGES[stage]["budget"])
    h = primary_s(stage, bud)
    return decide(score_at(n, stage, h), score_at(n, stage, FILTER_S), basins_at(n, stage, h))

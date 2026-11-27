"""HX2 worker prompts: HX1's task text plus the HX2 rules, the behaviour-cluster archive and the round's instruction.
Hidden-case scores never appear here; only the Thresholdout bit does."""
from pathlib import Path

import controller as K
import measures as M

RULES = """
## How methods are judged in this run
- Each method also runs on hidden topologies you never see. Per method you get one coarse, noisy bit: whether its
  development gain over the incumbent (or over the library control while there is no incumbent) also shows on the
  hidden topologies ("gain holds on hidden") or not ("gain does not hold on hidden").
- A method becomes the incumbent only if a re-run with a different seed confirms its development score and it is no
  worse than the incumbent on either development case. Gains on one case only do not count.
- Methods are grouped by behaviour, not by description: the final designs they reach, which library donors survive
  into their final population, and the shape of their loss curve. Two methods whose behaviour differs by no more than
  a re-run of the same code are in the same behaviour cluster.
"""


def fmt(v):
    return "none" if v is None else f"{v:+.4f}"


def archive(recs):
    if not recs:
        return "Archive: nothing tried yet."
    inc = K.incumbent(recs)
    out = []
    if inc:
        m, pc, noise = M.confirmed(inc["runs"])
        out.append(f"Incumbent: round {inc['round']} ({inc['title'][:80]}), confirmed development score {fmt(m)} "
                   f"(" + ", ".join(f"{c} {fmt(v)}" for c, v in pc.items()) + f"; re-run difference {fmt(noise)}).")
    else:
        out.append("No confirmed incumbent yet.")
    out.append("Behaviour clusters (B<n>):")
    for cid, e in sorted(K.cluster_table(recs).items()):
        n = len(e["members"])
        out.append(f"- B{cid}: rounds {e['members']}, best {fmt(min(e['scores']) if e['scores'] else None)}, "
                   f"library-race scaffold in {e['lib_race']}/{n}, coarse grids in {e['lowfi']}/{n}, surviving "
                   f"donors per case {round(sum(e['survivors']) / max(1, len(e['survivors'])))}")
    out.append("Methods tried (round, mode, behaviour cluster, title -> development score per case; re-run; hidden):")
    for r in recs:
        runs = r.get("runs") or {}
        sc = ", ".join(f"{c} " + "/".join(fmt(x) for x in v) for c, v in runs.items()) or r.get("status", "?")
        sig = {True: "gain holds on hidden", False: "gain does not hold on hidden", None: "n/a"}[r.get("signal")]
        out.append(f"- r{r['round']:02d} {r['mode']:8s} {('B' + str(r['cluster'])) if r.get('cluster') else '-':4s} "
                   f"{(r.get('title') or '(untitled)')[:80]} -> {sc}; {sig}" + ("; INCUMBENT" if r.get("incumbent")
                                                                              else ""))
    return "\n".join(out)


def dev_feedback(rec):
    lines = []
    for c, r in (rec.get("dev_raw") or {}).items():
        lines.append(f"- {c}: status {r.get('status')}, best at 5/10/15 min " + "/".join(
            fmt((r.get("best_at") or {}).get(s)) for s in ("300", "600", "900")) + f", {r.get('evals', 0)} rows")
        if r.get("error"):
            lines.append(f"  error: {str(r['error'])[-900:]}")
        if r.get("stdout_tail"):
            lines.append(f"  output tail: {r['stdout_tail'][-600:]}")
    return "\n".join(lines)


def instruction(mode, detail, recs):
    if mode == "free":
        return ""
    if mode == "exploit":
        inc = K.incumbent(recs)
        return ("\nRefine and strengthen the incumbent method, keeping its mechanism:\n```python\n"
                f"{Path(inc['candidate']).read_text()}\n```")
    if mode == "nurture":
        line = K.lines(recs)[detail]
        ok = [r for r in line if r.get("runs") and all(v[0] is not None for v in r["runs"].values())]
        ref = min(ok, key=lambda r: M.confirmed(r["runs"])[0]) if ok else line[-1]
        return (f"\nThis round continues a new mechanism (attempt {len(line) + 1} of {K.ATTEMPTS}). Fix and strengthen "
                "it while keeping its key idea; do not fall back to the incumbent's approach. Its last result:\n"
                f"{dev_feedback(line[-1])}\nThe method:\n```python\n{Path(ref['candidate']).read_text()}\n```")
    inc = K.incumbent(recs)
    tab = K.cluster_table(recs)
    avoid = sorted({c for c, e in tab.items() if len(e["members"]) >= 3} | ({inc["cluster"]} if inc and
                                                                             inc.get("cluster") else set()))
    desc = "; ".join(f"B{c} (rounds {tab[c]['members']}, library-race scaffold in {tab[c]['lib_race']}/"
                     f"{len(tab[c]['members'])})" for c in avoid if c in tab)
    return ("\nYour method must behave differently from these behaviour clusters: " + (desc or "the incumbent's") +
            ". It will be judged by behaviour (the final designs it reaches, which library donors survive into its "
            "final population, the shape of its loss curve), not by its description. Choose a substantially "
            "different mechanism. Do not mention this instruction in TITLE or MECHANISM.")

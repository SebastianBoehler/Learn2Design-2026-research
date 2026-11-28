"""ST1 starts (docs/research/2026-11-28-st1-protocol.md): our deepest feasible four-hour endpoint per Round 4 case.

Scans existing raw under fused2/data for official-limit, broadband, 14400 s runs on the ten Round 4 topologies:
  result.json  (fused_runner / CT1 / GS1 schema): status success, budget 14400, best_bounded, no power_margin, no band
  *.json       (HX1 evaluator schema, data/hx1-*/raw): status ok, budget_s 14400, best_x (bounded)
and keeps the lowest `best` per case. No new topologies, no new runs.

    .venv/bin/python lab/st1/starts.py        # writes data/st1-20261128/starts.jsonl and prints the table
"""
import glob, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/st1-20261128"
BUDGET = 14400.0


def r4_cases():
    rows = [l.split() for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
    return {int(t): (f"r4-c{k}", int(o)) for k, t, o in rows}


def candidate(path, d):
    """(best, bounded x, cluster) if this file is an eligible four-hour official-limit endpoint, else None."""
    if "best_bounded" in d:
        ok = (d.get("status") == "success" and float(d.get("budget") or 0) == BUDGET and d.get("best") is not None
              and "power_margin" not in d and not d.get("band") and d.get("optimizer") != "polish")
        return (float(d["best"]), d["best_bounded"], d.get("cluster")) if ok else None
    if "best_x" in d and "budget_s" in d:
        ok = d.get("status") == "ok" and float(d["budget_s"]) == BUDGET and d.get("best") is not None and d["best_x"]
        return (float(d["best"]), d["best_x"], "hx1-evaluator") if ok else None
    return None


def scan(cases):
    best = {}
    files = glob.glob(str(F2 / "data/**/result.json"), recursive=True)
    files += glob.glob(str(F2 / "data/hx1*/raw/*/*.json"))
    for f in sorted(set(files)):
        if "/st1-" in f:
            continue
        try:
            d = json.loads(Path(f).read_text())
        except (ValueError, OSError):
            continue
        if not isinstance(d, dict) or d.get("topology_seed") not in cases:
            continue
        c = candidate(f, d)
        if c is None:
            continue
        case, oseed = cases[d["topology_seed"]]
        if case not in best or c[0] < best[case]["best"]:
            best[case] = dict(case=case, topology_seed=d["topology_seed"], optimizer_seed=oseed, best=c[0],
                              best_bounded=[float(v) for v in c[1]], cluster=c[2],
                              source=str(Path(f).relative_to(F2)),
                              source_sha256=hashlib.sha256(Path(f).read_bytes()).hexdigest())
    return best


def main():
    cases = r4_cases()
    best = scan(cases)
    order = sorted(best, key=lambda c: int(c.split("c")[-1]))
    DATA.mkdir(parents=True, exist_ok=True)
    with open(DATA / "starts.jsonl", "w") as fh:
        for c in order:
            fh.write(json.dumps(best[c]) + "\n")
    for c in order:
        r = best[c]
        print(f"{c:7s} {r['best']:+.4f} {r['cluster'] or '-':14s} {r['source']}")
    print(f"{len(order)} cases, mean {sum(best[c]['best'] for c in order) / max(len(order), 1):+.4f}")
    return 0 if len(order) == len(cases) else 1


if __name__ == "__main__":
    sys.exit(main())

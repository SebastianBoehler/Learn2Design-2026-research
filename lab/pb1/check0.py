"""PB1 check 0 (docs/research/2026-11-30-pb1-protocol.md): does our depth, and the leaders', track the number of
directional-beamsplitter (circulator) cells? Existing data only.

    .venv/bin/python -m lab.pb1.check0        # prints the table; writes data/pb1-20261130/check0.json
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / ".journal/day-review-20261011/fused2/data"
OUT = D / "pb1-20261130"
LEADERS = ("seament", "asuka", "wzyfromhust")


def n_circulators(topology):
    """Topology string: 9 interior chars (A-D beamsplitter, E-H directional beamsplitter), '-', 12 boundary chars."""
    return sum(ch in "EFGH" for ch in topology.split("-")[0])


def spearman(a, b):
    from scipy.stats import spearmanr
    r = spearmanr(a, b)
    return dict(rho=float(r.statistic), p=float(r.pvalue))


def main():
    topo = {}
    for line in (D / "lab/atlas/topologies.jsonl").read_text().splitlines():
        r = json.loads(line)
        topo[r["topology_seed"]] = r["topology"]
    starts = [json.loads(l) for l in (D / "st1-20261128/starts.jsonl").read_text().splitlines() if l.strip()]
    runs = list(csv.DictReader(open(D / "official-round4/runs.csv")))
    lead = {p: {int(r["run_number"]): float(r["score_loss"]) for r in runs if r["participant_id"] == p} for p in LEADERS}
    rows = []
    for s in starts:
        k = int(s["case"].split("c")[-1])
        rows.append(dict(case=s["case"], topology=topo[s["topology_seed"]], n_dbs=n_circulators(topo[s["topology_seed"]]),
                         ours=s["best"], **{p: lead[p][k] for p in LEADERS}))
    n = [r["n_dbs"] for r in rows]
    out = dict(rows=rows, ours=spearman(n, [r["ours"] for r in rows]),
               gap_to_seament=spearman(n, [r["ours"] - r["seament"] for r in rows]),
               **{p: spearman(n, [r[p] for r in rows]) for p in LEADERS})
    phys = [json.loads(l) for l in (D / "lab/atlas/physics.jsonl").read_text().splitlines()]
    best, cnt = {}, {}
    for r in phys:
        if r.get("feasible"):
            t = r["topology_seed"]
            cnt[t] = cnt.get(t, 0) + 1
            best[t] = min(best.get(t, 9e9), r["loss"])
    keep = [t for t in best if cnt[t] >= 5 and t in topo]
    out["atlas"] = dict(n_topologies=len(keep), **spearman([n_circulators(topo[t]) for t in keep], [best[t] for t in keep]))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "check0.json").write_text(json.dumps(out, indent=1))
    for r in rows:
        print(f"{r['case']:7s} {r['topology']} dbs={r['n_dbs']} ours={r['ours']:+.3f} "
              + " ".join(f"{p}={r[p]:+.3f}" for p in LEADERS))
    print({k: v for k, v in out.items() if k != "rows"})


if __name__ == "__main__":
    main()

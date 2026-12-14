"""K3 branching readout: a branch batch against its recycle pair, per case, with round/copy accounting."""
import glob, json, os, statistics as S, sys
RAW = ".journal/day-review-20261011/fused2/data/lab/raw"
branch, pair = sys.argv[1], sys.argv[2]
rows = []
for f in sorted(glob.glob(f"{RAW}/{branch}/r4-c*/result.json"), key=lambda p: int(p.split("/r4-c")[1].split("-")[0])):
    k = f.split("/")[-2]; c = int(k.split("-")[1][1:])
    pf = f"{RAW}/{pair}/{k}/result.json"
    if not os.path.exists(pf):
        continue
    a, b = json.load(open(f)), json.load(open(pf))
    rounds = [p for p in a["phase_log"] if p["phase"] == "branch"]
    cut = next((p["t"] for p in a["phase_log"] if p["phase"] == "halving"), None)
    copies = [l for l in a["lanes"] if l.get("family") is not None]
    best = min(a["lanes"], key=lambda l: l["best_loss"] if l["best_loss"] is not None else 9)
    fams = rounds[-1]["families"] if rounds else None
    ok = all(r["devices"] == ["cuda:0"] and r["status"] == "success" for r in (a, b))
    print(f"c{c:<3} {branch[:4]} {a['best']:+.3f}  {pair[:4]} {b['best']:+.3f}  diff {a['best']-b['best']:+.3f} | cut {cut and round(cut)} s, "
          f"rounds {len(rounds)}, copies {len(copies)} (median q {S.median([l['queries'] for l in copies]) if copies else 0:.0f}), "
          f"families at end {fams}, best lane {best['lane']} {'copy' if best.get('family') is not None else 'original'}{'' if ok else '  NOT GPU/SUCCESS'}")
    if ok and c >= 3:
        rows.append(a["best"] - b["best"])
if len(rows) > 1:
    print(f"c3-c10 so far: {branch[:4]} - {pair[:4]} = {S.mean(rows):+.3f} ± {S.stdev(rows)/len(rows)**.5:.3f} (se), branch deeper on {sum(d < 0 for d in rows)}/{len(rows)}")

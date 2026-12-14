"""K3 branching readout: a branch batch against its recycle pair, per case, with round/copy accounting."""
import glob, json, os, statistics as S, sys
RAW = ".journal/day-review-20261011/fused2/data/lab/raw"
# Each argument may list reruns, e.g. b213,b219: per case the first GPU/success result wins.
branch, pair = sys.argv[1], sys.argv[2]


def gpu(r):
    return r["devices"] == ["cuda:0"] and r["status"] == "success"


def load(batches, k):
    found = [json.load(open(p)) for b in batches.split(",") if os.path.exists(p := f"{RAW}/{b}/{k}/result.json")]
    return next((r for r in found if gpu(r)), found[0] if found else None)


keys = sorted({p.split("/")[-2] for b in branch.split(",") for p in glob.glob(f"{RAW}/{b}/r4-c*/result.json")},
              key=lambda k: int(k.split("-")[1][1:]))
rows = []
for k in keys:
    c = int(k.split("-")[1][1:])
    a, b = load(branch, k), load(pair, k)
    if a is None or b is None:
        continue
    rounds = [p for p in a["phase_log"] if p["phase"] == "branch"]
    cut = next((p["t"] for p in a["phase_log"] if p["phase"] == "halving"), None)
    copies = [l for l in a["lanes"] if l.get("family") is not None]
    best = min(a["lanes"], key=lambda l: l["best_loss"] if l["best_loss"] is not None else 9)
    fams = rounds[-1]["families"] if rounds else None
    ok = gpu(a) and gpu(b)
    print(f"c{c:<3} {branch.split(',')[0][:4]} {a['best']:+.3f}  {pair.split(',')[0][:4]} {b['best']:+.3f}  diff {a['best']-b['best']:+.3f} | cut {cut and round(cut)} s, "
          f"rounds {len(rounds)}, copies {len(copies)} (median q {S.median([l['queries'] for l in copies]) if copies else 0:.0f}), "
          f"families at end {fams}, best lane {best['lane']} {'copy' if best.get('family') is not None else 'original'}{'' if ok else '  NOT GPU/SUCCESS'}")
    if ok and c >= 3:
        rows.append(a["best"] - b["best"])
if len(rows) > 1:
    print(f"c3-c10 so far: {branch.split(',')[0][:4]} - {pair.split(',')[0][:4]} = {S.mean(rows):+.3f} ± {S.stdev(rows)/len(rows)**.5:.3f} (se), branch deeper on {sum(d < 0 for d in rows)}/{len(rows)}")

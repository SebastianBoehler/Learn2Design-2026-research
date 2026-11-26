"""HX1 development readout: per arm, family coverage, dominant share, duplicates, best score by round, best per family.

    .venv/bin/python lab/hx1/readout.py
"""
import json, sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cluster as C  # noqa: E402
import llm  # noqa: E402
from orchestrate import ARMS, gpu_spent, load  # noqa: E402


def fmt(x):
    return "none" if x is None else f"{x:+.4f}"


def arm_summary(arm):
    recs = load(arm)
    fams = [r["label"]["code"] for r in recs]
    c = Counter(fams)
    best, path = None, []
    for r in recs:
        if r["score"] is not None and (best is None or r["score"] < best):
            best = r["score"]
        path.append(best)
    per_fam = {}
    for r in recs:
        f = r["label"]["code"]
        if r["score"] is not None and (f not in per_fam or r["score"] < per_fam[f]["score"]):
            per_fam[f] = dict(score=r["score"], round=r["round"], title=r["title"])
    first = {}
    for i, f in enumerate(fams, 1):
        first.setdefault(f, i)
    return dict(arm=arm, rounds=len(recs), families=len(c), counts=dict(c.most_common()),
                dominant_share=(c.most_common(1)[0][1] / len(recs)) if recs else None,
                duplicates=sum(1 for r in recs if r.get("duplicate_of")),
                errors=sum(1 for r in recs if r["score"] is None), best_by_round=path, best_per_family=per_fam,
                assigned_match=sum(1 for r in recs if r.get("assigned") and r["assigned"] == r["label"]["code"]),
                assigned_any=sum(1 for r in recs if r.get("assigned") and r["assigned"] in
                                 (r["label"]["code"], r["label"].get("secondary"))),
                assigned_n=sum(1 for r in recs if r.get("assigned")),
                rows=[(r["round"], r["mode"], r["label"]["code"], r["label"].get("secondary"), r["status"],
                       {c: (v.get("best_at") or {}).get("900") for c, v in r["per_case"].items()}, r["score"],
                       r["title"][:80]) for r in recs])


def main():
    ctl = json.loads((C.DATA / "controls.json").read_text()) if (C.DATA / "controls.json").exists() else {}
    out = dict(controls=ctl, arms={a: arm_summary(a) for a in ARMS}, gpu_h=gpu_spent(), usd=llm.spent())
    (C.DATA / "readout-dev.json").write_text(json.dumps(out, indent=1))
    for k, v in ctl.items():
        print(f"control {k}: {fmt(v['score'])} {v['per_case']}")
    for a, s in out["arms"].items():
        print(f"\n== {a}: {s['rounds']} rounds, {s['families']} families, dominant share "
              f"{fmt(s['dominant_share'])}, duplicates {s['duplicates']}, no score {s['errors']}")
        if s["assigned_n"]:
            print(f"   assigned family = primary label {s['assigned_match']}/{s['assigned_n']}, "
                  f"primary or secondary {s['assigned_any']}/{s['assigned_n']}")
        print("   counts", s["counts"])
        for row in s["rows"]:
            print("  ", row[0], row[1], f"{row[2]}/{row[3]}", row[4], {k: fmt(v) for k, v in row[5].items()},
                  fmt(row[6]), row[7])
        print("   best per family:", {f: (fmt(v["score"]), v["round"]) for f, v in s["best_per_family"].items()})
    print(f"\nGPU {out['gpu_h']:.2f} A100-h, model calls {out['usd']:.2f} USD")


if __name__ == "__main__":
    main()

"""HX3 checks readout: compile cache (B), packing (A), low-fi rank fidelity (C), eval-budget determinism (D).

    .venv/bin/python lab/hx3/readout.py > data/hx3-checks-20261127/readout.txt
Reads data/hx3-checks-20261127/raw/<batch>/; prints tables and writes summary.json next to raw/.
"""
import csv
import json
import re
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DATA = HERE.parents[1] / ".journal/day-review-20261011/fused2/data/hx3-checks-20261127"


def runs(batch, prefix=""):
    """Result jsons of one batch, or (batch "*") of every batch, optionally only names starting with prefix."""
    ds = sorted((DATA / "raw").glob("*")) if batch == "*" else [DATA / "raw" / batch]
    return {p.stem: json.loads(p.read_text()) for d in ds if d.is_dir() for p in sorted(d.glob(f"{prefix}*.json"))}


def smi(batch, g):
    """(mean GPU util % while busy, peak memory MiB) from the 2 s nvidia-smi samples."""
    p = DATA / "raw" / batch / f"gpu{g}.smi.csv"
    if not p.exists():
        return None, None
    rows = [r for r in csv.reader(p.open()) if len(r) >= 4]
    util = [float(r[1]) for r in rows if r[1].strip().replace(".", "").isdigit()]
    mem = [float(r[3]) for r in rows if r[3].strip().replace(".", "").isdigit()]
    busy = [u for u in util if u > 0]
    return (round(st.mean(busy), 1) if busy else None), (max(mem) if mem else None)


def cache_table():
    out = []
    for name, r in runs("b-cache").items():
        c = r.get("cache", {})
        out.append(dict(run=name, wave=name.split("-")[0], status=r.get("status"), setup_s=r.get("setup_s"),
                        first_eval_s=r.get("first_eval_s"), first_lowfi10_s=(r.get("first_lowfi_s") or {}).get("10"),
                        state=c.get("state"), hits=c.get("hits"), misses=c.get("misses"), hit_rate=c.get("hit_rate")))
    by = {}
    for row in out:
        by.setdefault(row["wave"], []).append(row)
    summ = {w: dict(n=len(v), first_eval_s=[x["first_eval_s"] for x in v], first_lowfi10_s=[x["first_lowfi10_s"] for x in v],
                    setup_s=[x["setup_s"] for x in v], hit_rate=[x["hit_rate"] for x in v]) for w, v in by.items()}
    return out, summ


def equiv_rate(r, cost):
    """Full-eval equivalents per second of wall after the first full evaluation."""
    if not r.get("first_eval_s") or not r.get("wall_s"):
        return None
    lo = sum(n * cost.get(k, 1.0) for k, n in (r.get("lowfi_by_nfreq") or {}).items())
    t = r["wall_s"] - min([r["first_eval_s"], *[v for v in (r.get("first_lowfi_s") or {}).values()]])
    return (r["evals"] + lo) / t if t > 0 else None


def pack_table(cost):
    solo = {}
    for name, r in runs("a-solo").items():
        m = re.match(r"n1-(\w+)-(c\d+)", name)
        solo[m.groups()] = r
    rows = []
    for batch in ("a-solo", "a-pack", "ac-mps-lowfi"):
        for name, r in runs(batch).items():
            m = re.match(r"(n\d+(?:mps)?)-(\w+)-(c\d+)", name)
            if not m:
                continue
            tag, c, t = m.groups()
            ref = solo.get((c, t), {})
            g = (r.get("pack") or {}).get("CUDA_VISIBLE_DEVICES")
            rows.append(dict(batch=batch, run=name, n=tag, cand=c, topo=t, status=r.get("status"),
                             first_eval_s=r.get("first_eval_s"), full_evals=r.get("evals"),
                             rate=equiv_rate(r, cost), best300=(r.get("best_at") or {}).get("300"),
                             best600=(r.get("best_at") or {}).get("600"),
                             solo300=(ref.get("best_at") or {}).get("300"), solo600=(ref.get("best_at") or {}).get("600"),
                             solo_rate=equiv_rate(ref, cost) if ref else None, cache=(r.get("cache") or {}).get("state"),
                             gpu=g))
    agg = {}
    for row in rows:
        k = (row["batch"], row["n"])
        a = agg.setdefault(k, dict(rates=[], rel=[], d300=[], d600=[]))
        if row["rate"]:
            a["rates"].append(row["rate"])
            if row["solo_rate"]:
                a["rel"].append(row["rate"] / row["solo_rate"])
        for m in ("300", "600"):
            if row[f"best{m}"] is not None and row[f"solo{m}"] is not None:
                a[f"d{m}"].append(row[f"best{m}"] - row[f"solo{m}"])
    summ = {f"{b}/{n}": dict(runs=len(a["rates"]), per_run_rate=round(st.mean(a["rates"]), 1) if a["rates"] else None,
                             aggregate_rate=round(sum(a["rates"]), 1),
                             per_run_vs_solo=round(st.mean(a["rel"]), 3) if a["rel"] else None,
                             mean_best_minus_solo_300=round(st.mean(a["d300"]), 3) if a["d300"] else None,
                             mean_best_minus_solo_600=round(st.mean(a["d600"]), 3) if a["d600"] else None)
            for (b, n), a in agg.items()}
    return rows, summ


def lowfi_table():
    out = {}
    for name, r in runs("*", "lowfi-").items():
        out[name] = dict(rel_cost=r.get("rel_cost"), call_s=r.get("call_s"), first_call_s=r.get("first_call_s"),
                         build_s=r.get("build_s"),
                         pooled={k: dict(spearman=v["spearman_feasible"], top16_in_32=v["top16_in_32"],
                                         feas_agree=v["feas_agree"], n=v["n_feasible_full"])
                                 for k, v in r["pooled"].items()},
                         by_snap={s: {k: v["spearman_feasible"] for k, v in d["compare"].items()}
                                  for s, d in r["snaps"].items()})
    return out


def det_table():
    r = {**runs("d-det"), **runs("d-detx")}  # d-detx: XLA_FLAGS=--xla_gpu_deterministic_ops=true
    pairs = [("det-steered-c2-a", "det-steered-c2-b"), ("det-long-c4-p0", "det-long-c4-p1"),
             ("det-long-c4-p0", "det-long-c4-solo"), ("detx-steered-c2-a", "detx-steered-c2-b"),
             ("detx-long-c4-a", "detx-long-c4-b")]
    out = []
    for a, b in pairs:
        if a in r and b in r:
            ra, rb = r[a], r[b]
            out.append(dict(a=a, b=b, best_a=ra.get("best"), best_b=rb.get("best"), same_best=ra.get("best") == rb.get("best"),
                            same_trace=ra.get("trace") == rb.get("trace"), wall_a=ra.get("wall_s"), wall_b=rb.get("wall_s"),
                            equiv_a=ra.get("equiv"), patched=ra.get("time_patched"), status=(ra.get("status"), rb.get("status"))))
    return out


def main():
    lowfi = lowfi_table()
    costs = [v["rel_cost"] for v in lowfi.values() if v["rel_cost"]]
    cost = {k: round(st.mean(c[k] for c in costs), 3) for k in costs[0]} if costs else {"5": 0.1, "10": 0.2, "25": 0.5}
    cache_rows, cache_summ = cache_table()
    pack_rows, pack_summ = pack_table(cost)
    det = det_table()
    summary = dict(lowfi_cost_mean=cost, cache=cache_summ, packing=pack_summ, lowfi=lowfi, determinism=det,
                   smi={b: {g: smi(b, g) for g in range(4)} for b in ("a-solo", "a-pack", "ac-mps-lowfi", "d-det", "d-detx")})
    (DATA / "summary.json").write_text(json.dumps(dict(summary, cache_rows=cache_rows, pack_rows=pack_rows), indent=1))
    print("== B compile cache (wall s from clock start; probe candidate) ==")
    for row in cache_rows:
        print("  ", row)
    print("== A packing ==")
    for k, v in pack_summ.items():
        print("  ", k, v)
    print("   nvidia-smi (mean busy util %, peak MiB):", summary["smi"])
    print("== C low-fi ==  mean rel cost", cost)
    for k, v in lowfi.items():
        print("  ", k, json.dumps(v["pooled"]), "by snap", v["by_snap"])
    print("== D determinism ==")
    for row in det:
        print("  ", row)


if __name__ == "__main__":
    main()

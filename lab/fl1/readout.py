"""FL1 readout (pre-registered in docs/research/2026-11-28-fl1-protocol.md). No pass/fail cut.

Best feasible loss at 600/900/1200/1800 s on the harness clock for REF (DL1 lib-v5 Leonardo runs), L4 and AD, paired
per Round 4 case: L4 - REF, AD - REF, L4 - AD as mean with a bootstrap 95 % CI over cases (4000 resamples, seed
20261128) and wins (first arm deeper). Descriptive: compile seconds per grid, time of the cut to 64, evaluation
counts, final-phase steps, AD's level counts; the fidelity check if present.

    .venv/bin/python lab/fl1/readout.py      # writes data/fl1-20261128/readout.txt and readout.json
"""
import json, re
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data/fl1-20261128"
REF = F2 / "data/dl1-20261128/raw"
MARKS = (600, 900, 1200, 1800)
CASES = [f"r4-c{i}" for i in range(1, 11)]
PAIRS = (("l4", "ref"), ("ad", "ref"), ("l4", "ad"))


def boot(d, n=4000):
    d = np.asarray(d, float)
    bs = d[np.random.default_rng(20261128).integers(0, len(d), (n, len(d)))].mean(1)
    return float(d.mean()), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def at(r, s):
    v = [b for t, b, *_ in r.get("trace", []) if t <= s and b is not None]
    return min(v) if v else None


def log_facts(p):
    txt = Path(str(p).replace(".json", ".stdout.txt"))
    txt = txt.read_text() if txt.exists() else ""
    out = dict(compile_s={})
    for m in re.finditer(r"lowfi (\d+) compile seconds (\S+)", txt):
        out["compile_s"][m.group(1)] = float(m.group(2))
    m = re.search(r"lowfi compile seconds (\S+)", txt)
    if m:
        out["compile_s"]["10"] = float(m.group(1))
    m = re.search(r"cut to 64, full merit\s+\S+\s+t\s+(\S+)", txt)
    out["cut64_t"] = float(m.group(1)) if m else None
    ks = [int(k) for k in re.findall(r"refresh \S+ k (\d+)", txt)]
    out["final_steps_at_last_refresh"] = ks[-1] if ks else None
    out["reranks"] = [m.group(1) for m in re.finditer(r"rerank \d+ levels (\[[^\]]*\])", txt)]
    return out


def load():
    arms = {"ref": {}, "l4": {}, "ad": {}}
    for p in sorted(REF.glob("r4-b*/r4-c*-rep2-long-v5.json")):
        arms["ref"][p.name.split("-rep2-long")[0]] = p
    for a in ("l4", "ad"):
        for p in sorted((DATA / "raw").glob(f"r4-{a}-b*/r4-c*-rep2-long-{a}.json")):
            arms[a][p.name.split("-rep2-long")[0]] = p
    rows = {}
    for a, d in arms.items():
        for c, p in d.items():
            r = json.loads(p.read_text())
            rows.setdefault(c, {})[a] = dict(status=r.get("status"), best=r.get("best"), evals=r.get("evals"),
                                             lowfi_evals=r.get("lowfi_evals"), first_eval_s=r.get("first_eval_s"),
                                             job=r.get("job_id"), marks={s: at(r, s) for s in MARKS}, **log_facts(p))
    return rows


def fidelity():
    out = []
    for p in sorted((DATA / "raw").glob("fid-b*/fid-*.json")):
        r = json.loads(p.read_text())
        for name, s in r["sets"].items():
            c = s["compare"]
            out.append(f"  {r['topology_seed']:>10} {name} n {s['n']:3d} full min {s['full_min']:+.3f} median "
                       f"{s['full_median']:+.3f} | " + " | ".join(
                           f"{nf}: rho {v['spearman']:.4f} top8/16 {v['top8_in_16']} argmin#{v['argmin_full_rank']} "
                           f"cos {v['grad_cos_median']:.4f}/{v['grad_cos_q10']:.3f} off {v['mean_offset']:+.4f}"
                           for nf, v in c.items()))
    return out


def main():
    rows = load()
    out = ["FL1 readout (docs/research/2026-11-28-fl1-protocol.md); REF = DL1 lib-v5 Leonardo runs",
           "runs: " + ", ".join(f"{a} {sum(a in rows.get(c, {}) for c in CASES)}/10" for a in ("ref", "l4", "ad")),
           f"{'case':7s} {'REF':>7s} {'L4':>7s} {'AD':>7s}   cut64_t ref/l4/ad   compile s l4 | ad   status"]
    for c in CASES:
        r = rows.get(c, {})
        f = [r.get(a, {}).get("marks", {}).get(1800) for a in ("ref", "l4", "ad")]
        out.append(f"{c:7s} " + " ".join(f"{x:+7.3f}" if x is not None else "      ." for x in f) + "   " +
                   "/".join(str(r.get(a, {}).get("cut64_t")) for a in ("ref", "l4", "ad")) + "   " +
                   f"{r.get('l4', {}).get('compile_s')} | {r.get('ad', {}).get('compile_s')}   " +
                   "/".join(str(r.get(a, {}).get("status", "absent")) for a in ("ref", "l4", "ad")))
    con = {}
    for s in MARKS:
        means = {a: [rows[c][a]["marks"][s] for c in CASES if a in rows.get(c, {}) and rows[c][a]["marks"][s] is not None]
                 for a in ("ref", "l4", "ad")}
        line = f"at {s:4d} s: " + "  ".join(f"{a.upper()} {np.mean(v):+.3f} ({len(v)})" for a, v in means.items() if v)
        out.append(line)
        for x, y in PAIRS:
            both = [c for c in CASES if x in rows.get(c, {}) and y in rows.get(c, {})
                    and None not in (rows[c][x]["marks"][s], rows[c][y]["marks"][s])]
            d = [rows[c][x]["marks"][s] - rows[c][y]["marks"][s] for c in both]
            if len(d) < 3:
                out.append(f"    {x.upper()} - {y.upper()}: {len(d)} pairs, no contrast")
                continue
            mu, lo, hi = boot(d)
            con[f"{x}-{y}@{s}"] = dict(n=len(d), mean=mu, lo=lo, hi=hi, wins=sum(v < 0 for v in d))
            out.append(f"    {x.upper()} - {y.upper()}: {mu:+.3f} (CI {lo:+.3f} to {hi:+.3f}), "
                       f"{x.upper()} deeper {sum(v < 0 for v in d)}/{len(d)}")
    fid = fidelity()
    if fid:
        out += ["-- fidelity check (grid vs 50 frequencies; E endpoints, P perturbations of the deepest)"] + fid
    (DATA / "readout.txt").write_text("\n".join(out) + "\n")
    (DATA / "readout.json").write_text(json.dumps(dict(cases=rows, contrasts=con), indent=1, default=str))
    print("\n".join(out))


if __name__ == "__main__":
    main()

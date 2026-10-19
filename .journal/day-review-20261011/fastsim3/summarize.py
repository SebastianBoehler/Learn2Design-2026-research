"""Merge parity shard files and print the README table.

    python summarize.py OUT_SUMMARY.json FILE.jsonl [FILE.jsonl ...]
"""
import json
import sys

import numpy as np

sys.path.insert(0, __import__("os").path.dirname(__file__))
from parity import TOL_GRAD, TOL_LOSS, summarize  # noqa: E402


def main():
    out, files = sys.argv[1], sys.argv[2:]
    rows = [json.loads(l) for f in files for l in open(f) if l.strip()]
    errors = [r for r in rows if r.get("point") == "ERROR"]
    rows = [r for r in rows if r.get("point") != "ERROR"]
    s = summarize(rows, None)
    s["errors"] = errors
    groups = {"random": [r for r in rows if r["point"].startswith("rand")],
              "saturated": [r for r in rows if r["point"].startswith("edge")],
              "design": [r for r in rows if r["point"].startswith("design")]}
    s["by_group"] = {}
    print(f"tolerances: loss {TOL_LOSS}, grad {TOL_GRAD}")
    print(f"{'pair':22} {'group':10} {'n':>4} {'loss max':>9} {'loss p50':>9} {'grad max':>9} {'grad p50':>9} {'gradz max':>9} feas")
    for pair in ("fast_vs_refin", "fastb_vs_refin", "dense_vs_refin", "fast_vs_ref", "ref_vs_refin"):
        for g, rs in groups.items():
            rs = [r for r in rs if f"{pair}.loss_rel" in r]
            if not rs:
                continue
            lv = np.array([r[f"{pair}.loss_rel"] for r in rs])
            gv = np.array([r[f"{pair}.grad_rel"] for r in rs])
            zv = np.array([r[f"{pair}.gradz_rel"] for r in rs])
            fe = all(r[f"{pair}.feasible_equal"] for r in rs)
            s["by_group"][f"{pair}.{g}"] = dict(n=len(rs), loss_max=lv.max(), loss_p50=float(np.median(lv)), grad_max=gv.max(),
                                                 grad_p50=float(np.median(gv)), gradz_max=zv.max(), feasible_equal=fe,
                                                 n_loss_gt_1em6=int((lv > 1e-6).sum()), n_loss_gt_1em9=int((lv > 1e-9).sum()))
            print(f"{pair:22} {g:10} {len(rs):4d} {lv.max():9.1e} {np.median(lv):9.1e} {gv.max():9.1e} {np.median(gv):9.1e} {zv.max():9.1e} {fe}")
    d = [r for r in rows if "ref_vs_logged_abs" in r]
    if d:
        v = np.array([r["ref_vs_logged_abs"] for r in d])
        s["design_reproduction"] = dict(n=len(d), max=float(v.max()), p50=float(np.median(v)), n_gt_1e_6=int((v > 1e-6).sum()))
        print(f"design reproduction |ref - logged best|: n={len(d)} max {v.max():.1e} p50 {np.median(v):.1e} n>1e-6: {(v > 1e-6).sum()}")
    print("failures (fast vs refin):", s["fast_vs_refin.failures"])
    print("share_core false:", s["share_core.topologies_false"], " bitwise violations:", s["share_bitwise.violations"])
    print("pivot:", {k: v for k, v in s.items() if k.startswith("pivot.")})
    print("errors:", errors)
    with open(out, "w") as fh:
        json.dump(s, fh, indent=1, default=float)


if __name__ == "__main__":
    main()

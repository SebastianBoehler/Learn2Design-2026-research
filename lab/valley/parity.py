"""Compare the two evaluator cores and the coarse grid on identical y points."""
from __future__ import annotations

import argparse
import gc
import json
from pathlib import Path
import sys

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import jax
import numpy as np
from scipy.stats import spearmanr

from lab.valley.evaluator import Evaluator, chunk_limit, make_objective
from lab.valley.starts import FUSED, make_starts, pair_key

DEFAULT_CASES = FUSED / "data/hx4-20261128/dev-cases.json"


def evaluate(obj, gamma, y, chunk):
    evaluator = Evaluator(obj, gamma)
    obj.start_logging()
    rows = [evaluator.evaluate(y[i:i + chunk]) for i in range(0, len(y), chunk)]
    if obj.eval_count != len(y):
        raise RuntimeError("evaluation accounting disagreement")
    return {field: np.concatenate([getattr(row, field) for row in rows]) for field in
            ("losses", "gradients", "feasible", "sensitivity", "penalties")}


def compare(ref, fast, coarse, n_donors):
    a, b = ref["gradients"], fast["gradients"]
    dot = np.einsum("ij,ij->i", a, b)
    na, nb = np.linalg.norm(a, axis=1), np.linalg.norm(b, axis=1)
    cosine = np.where((na == 0) & (nb == 0), 1.,
                      np.clip(dot / np.maximum(na * nb, 1e-300), -1., 1.))
    grad = np.linalg.norm(a - b, axis=1) / np.maximum(na, 1e-12)
    loss = np.abs(ref["losses"] - fast["losses"])
    relative = loss / np.maximum(np.abs(ref["losses"]), 1e-12)
    mismatch = ref["feasible"] != fast["feasible"]
    finite = np.isfinite(loss) & np.isfinite(grad) & np.isfinite(cosine)
    passed = finite & (loss <= 1e-6 + 1e-6 * np.abs(ref["losses"])) & (
        grad <= 1e-4) & (cosine >= .9999) & ~mismatch
    arrays = dict(loss_abs=loss, loss_rel=relative, grad_rel=grad, grad_cosine=cosine)
    rows = [dict(index=i, origin="donor" if i < n_donors else "random_y",
                 passed=bool(passed[i]), reference_loss=scalar(ref["losses"][i]),
                 difo_loss=scalar(fast["losses"][i]), coarse_loss=scalar(coarse["losses"][i]),
                 reference_feasible=bool(ref["feasible"][i]), difo_feasible=bool(fast["feasible"][i]),
                 coarse_feasible=bool(coarse["feasible"][i]),
                 **{k: scalar(v[i]) for k, v in arrays.items()}) for i in range(len(loss))]
    summary = {}
    for key, array in arrays.items():
        valid = array[np.isfinite(array)]
        summary[key] = dict(min=scalar(np.min(valid)), median=scalar(np.median(valid)),
                            max=scalar(np.max(valid))) if valid.size else None
    summary.update(points=len(rows), passed=bool(passed.all()), passed_points=int(passed.sum()),
                   invalid_points=int((~finite).sum()), feasible_mismatch=int(mismatch.sum()),
                   reference_feasible=int(ref["feasible"].sum()), difo_feasible=int(fast["feasible"].sum()),
                   coarse_feasible_mismatch=int((ref["feasible"] != coarse["feasible"]).sum()),
                   coarse_to_reference_spearman=scalar(spearmanr(coarse["losses"], ref["losses"]).statistic),
                   coarse_to_reference_sensitivity_spearman=scalar(
                       spearmanr(coarse["sensitivity"], ref["sensitivity"]).statistic))
    return summary, rows


def scalar(value):
    return float(value) if np.isfinite(value) else None


def run_case(case, args):
    seed = case["topology_seed"]
    ref, reference_info = make_objective(seed, "reference", penalty_weight=args.penalty_weight)
    target, pairs, bounds = ref._problem.topology_string, ref.optimization_pairs, np.asarray(ref.bounds)
    starts, lineage, library = make_starts(args.library, target, pairs, bounds, args.donors)
    chart = Evaluator(ref, args.beamsplitter_gamma).chart
    rng = np.random.default_rng(args.optimizer_seed)
    random_y = rng.uniform(-10, 10, (args.points - args.donors, ref.n_params))
    y = np.concatenate((chart.inverse(starts), random_y))
    reference = evaluate(ref, args.beamsplitter_gamma, y, args.chunk)
    del ref, chart
    jax.clear_caches()
    gc.collect()
    cores = {"reference": reference_info}

    def other(core, nfreq):
        obj, info = make_objective(seed, core, nfreq, penalty_weight=args.penalty_weight)
        if (obj._problem.topology_string != target or obj.optimization_pairs != pairs or
                not np.array_equal(obj.bounds, bounds)):
            raise ValueError("evaluator topology, parameter order or bounds differ")
        cores[f"{core}_{nfreq}"] = info
        return evaluate(obj, args.beamsplitter_gamma, y, args.chunk)

    fast = other("difo", 50)
    jax.clear_caches()
    gc.collect()
    coarse = other("reference", 10)
    summary, rows = compare(reference, fast, coarse, args.donors)
    return dict(**case, topology=target, library=library, donors=lineage, evaluator=cores,
                summary=summary, rows=rows, keys=list(map(pair_key, pairs)), y=y.tolist())


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cases", type=Path, default=DEFAULT_CASES)
    p.add_argument("--case-count", type=int, default=3)
    p.add_argument("--points", type=int, default=20)
    p.add_argument("--donors", type=int, default=10)
    p.add_argument("--chunk", type=int, default=4)
    p.add_argument("--optimizer-seed", type=int, default=1)
    p.add_argument("--penalty-weight", type=float, default=1.)
    p.add_argument("--beamsplitter-gamma", type=float, default=np.sqrt(2.))
    p.add_argument("--library", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    args = p.parse_args(argv)
    all_cases = json.loads(args.cases.read_text())["cases"]
    max_chunk = chunk_limit()
    if not 1 <= args.case_count <= len(all_cases) or not 1 <= args.chunk <= max_chunk:
        p.error(f"require 1–{len(all_cases)} cases and 1–{max_chunk} rows per call")
    if args.optimizer_seed < 0 or not 1 <= args.donors < args.points:
        p.error("require a nonnegative optimizer seed and 1 <= donors < points")
    cases = all_cases[:args.case_count]
    report = dict(passed=False, cases=[], status="running",
                  thresholds=dict(loss_atol=1e-6, loss_rtol=1e-6, grad_rtol=1e-4, cosine_min=.9999,
                                  feasibility_mismatches=0),
                  config={k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()})
    with args.out.open("x") as handle:
        json.dump(report, handle, allow_nan=False)
    try:
        for case in cases:
            result = run_case(case, args)
            report["cases"].append(result)
            print(json.dumps({"case": case["case"], **result["summary"]}), flush=True)
            jax.clear_caches()
            gc.collect()
        report.update(passed=all(case["summary"]["passed"] for case in report["cases"]),
                      status="completed")
    except Exception as error:
        report.update(status="failed", error=f"{type(error).__name__}: {error}")
        raise
    finally:
        args.out.write_text(json.dumps(report, allow_nan=False))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

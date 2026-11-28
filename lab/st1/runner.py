"""ST1 run wrapper: fused2/polish_runner.py (warm-start polish on the differometor-fast core) under scaled power limits.

    PYTHONPATH=<differometor-fast>/src:<fused2> python lab/st1/runner.py [--margin K] [--scope all|hard] \
        [--designs-from RESULT.json] -- <polish_runner flags: --topology-seed --designs --budget --out ...>

--margin K scales dfbench's power thresholds before any objective is built or traced (fused_runner's --power-margin
mechanism): scope `all` scales hard, soft and detector limits, `hard` only the 3.5 MW hard-side limit. dfbench's
objective is sensitivity loss + squashed-ReLU penalty and `is_feasible` checks the same thresholds, so under K > 1
`best` is the best loss feasible at K x the limits (not officially feasible). result.json gains `power_margin`.
--designs-from takes a previous stage's result.json (one line, topology_seed + best_bounded) and writes it as the
designs JSONL next to --out; the stage fails closed if that result has no best_bounded.
"""
import argparse, json, os, sys
from pathlib import Path

NAMES = {"all": ("HARD_SIDE_POWER_THRESHOLD", "SOFT_SIDE_POWER_THRESHOLD", "DETECTOR_POWER_THRESHOLD"),
         "hard": ("HARD_SIDE_POWER_THRESHOLD",)}


def apply_margin(margin, scope):
    """Scale dfbench's module-level thresholds; returns the record stored in result.json."""
    import dfbench.problems.base_problem as bp
    if not 0 < margin <= 100:
        raise ValueError("--margin must be in (0, 100]")
    for name in NAMES[scope]:
        setattr(bp, name, getattr(bp, name) * margin)
    return dict(factor=margin, scope=scope, hard=bp.HARD_SIDE_POWER_THRESHOLD, soft=bp.SOFT_SIDE_POWER_THRESHOLD,
                detector=bp.DETECTOR_POWER_THRESHOLD)


def designs_from(result_path, out_dir):
    d = json.loads(Path(result_path).read_text())
    if not d.get("best_bounded"):
        raise SystemExit(f"{result_path}: no best_bounded (status {d.get('status')}); stage not started")
    row = dict(topology_seed=d["topology_seed"], best=d.get("best"), best_bounded=d["best_bounded"],
               source=str(result_path), power_margin=d.get("power_margin"))
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    p = Path(out_dir) / "designs-in.jsonl"
    p.write_text(json.dumps(row) + "\n")
    return str(p)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cut = argv.index("--") if "--" in argv else len(argv)
    ap = argparse.ArgumentParser()
    ap.add_argument("--margin", type=float, default=1.0)
    ap.add_argument("--scope", default="all", choices=sorted(NAMES))
    ap.add_argument("--designs-from", default=None)
    a = ap.parse_args(argv[:cut])
    rest = argv[cut + 1:]
    if a.designs_from:
        out = rest[rest.index("--out") + 1]
        rest += ["--designs", designs_from(a.designs_from, out + "-in")]
    record = apply_margin(a.margin, a.scope) if a.margin != 1.0 else None
    import polish_runner
    orig = polish_runner.finish

    def finish(res, *args, **kw):
        res["st1"] = dict(margin=a.margin, scope=a.scope, designs_from=a.designs_from)
        if record:
            res["power_margin"] = record
        return orig(res, *args, **kw)

    polish_runner.finish = finish
    sys.argv = ["polish_runner.py", *rest]
    polish_runner.main()


if __name__ == "__main__":
    main()

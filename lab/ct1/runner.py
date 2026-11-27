"""CT1 run: fused2/fused_runner.py unchanged (same CLI, Objective, result.json schema and package hash) with the
algorithm replaced by CT1 (algo.py) and a `ct1` record added to result.json.

    PYTHONPATH=<differometor-fast>/src:<fused2> python runner.py --policy thr --threshold -0.3 \
        --k-steps 32 --commit-rows 4 --eval-equivalent --budget 14400 --library assets/lib-v4.json \
        --topology-seed T --optimizer-seed O --out DIR
Policies: ctl (S2fTX), thr --threshold X, rel --margin M, never, global --global-frac G --threshold X --steered PATH.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
CT1_SOURCES = ("algo.py", "policy.py", "global_phase.py", "runner.py")


def parse(argv):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--policy", required=True, choices=["ctl", "thr", "rel", "never", "global"])
    ap.add_argument("--threshold", type=float, default=None)
    ap.add_argument("--margin", type=float, default=None)
    ap.add_argument("--global-frac", type=float, default=None)
    ap.add_argument("--steered", default=None)
    ap.add_argument("--fresh-starts", type=int, default=256)
    c, rest = ap.parse_known_args(argv)
    need = dict(thr=["threshold"], rel=["margin"], **{"global": ["global_frac", "threshold", "steered"]})
    for k in need.get(c.policy, []):
        if getattr(c, k) is None:
            ap.error(f"--policy {c.policy} needs --{k.replace('_', '-')}")
    if "--commit-start" in rest:
        ap.error("CT1 sets its own commit checks")
    return c, rest


def main(argv=None):
    c, rest = parse(sys.argv[1:] if argv is None else argv)
    import fused_runner as FR
    from algo import CT1

    def make_algorithm(a, kw):
        kw = {k: v for k, v in kw.items() if k != "commit_start"}
        return CT1(policy=c.policy, threshold=c.threshold, margin=c.margin, global_frac=c.global_frac,
                   topology_seed=a.topology_seed, steered_path=c.steered, fresh_starts=c.fresh_starts, **kw), None

    orig_finish = FR.finish

    def finish(res, objective, algorithm, error, t0, a, out):
        rec = dict(getattr(algorithm, "ct1", {}))
        rec["archive_final"] = algorithm.archive.summary() if hasattr(algorithm, "archive") else None
        rec["sources_sha256"] = {f: hashlib.sha256((HERE / f).read_bytes()).hexdigest() for f in CT1_SOURCES}
        rec["cli"] = vars(c)
        res["ct1"] = json.loads(json.dumps(rec, default=float))
        return orig_finish(res, objective, algorithm, error, t0, a, out)

    FR.zs_cli.make_algorithm = make_algorithm
    FR.finish = finish
    sys.argv = [str(Path(FR.__file__))] + rest
    FR.main()


if __name__ == "__main__":
    main()

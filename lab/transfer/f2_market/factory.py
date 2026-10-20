"""F2 archive factory: solve archive instances cold (no donors) and append one JSONL row per instance.

    python factory.py --instances 0:64 --budget 40000 --out data/archive-shard0.jsonl --refs data/refs

Rows: instance_seed, best (z), best_train, best_test_skill, ref_test, evals, seed, arm=cold, source_sha.
Archive instances use seeds < 1000; evaluation instances use seeds >= 1000, so no target is in the archive.
Instances already present in --out are skipped (restartable). Shards are concatenated with `cat`.
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import runner  # noqa: E402

KEEP = ("instance_seed", "best", "best_train", "best_test_skill", "ref_test", "evals", "seed", "arm",
        "budget", "chains", "horizon", "family", "source_sha", "wall")


def parse_range(s):
    lo, hi = (int(x) for x in s.split(":"))
    return range(lo, hi)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", required=True, help="lo:hi (archive seeds must be < 1000)")
    ap.add_argument("--budget", type=int, default=40000)
    ap.add_argument("--chains", type=int, default=16)
    ap.add_argument("--seed", type=int, default=20261020)
    ap.add_argument("--refs", default=os.path.join(HERE, "data", "refs"))
    ap.add_argument("--jitter", type=float, default=None, help="family delay jitter (default: FAMILY)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(argv)
    seeds = parse_range(a.instances)
    assert max(seeds) < 1000, "archive seeds must stay below the evaluation range (>= 1000)"
    done = set()
    if os.path.exists(a.out):
        done = {json.loads(l)["instance_seed"] for l in open(a.out) if l.strip()}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    for s in seeds:
        if s in done:
            continue
        res = runner.run(s, "cold", a.seed, a.budget, a.chains, None, a.refs, ckpt=max(1000, a.budget // 10),
                         family=runner.family_from(a.jitter))
        res["instance_seed"] = s
        with open(a.out, "a") as fh:
            fh.write(json.dumps({k: res[k] for k in KEEP}) + "\n")
        print(s, round(res["best_train"], 5), round(res["best_test_skill"], 3), res["wall"], flush=True)


if __name__ == "__main__":
    main()

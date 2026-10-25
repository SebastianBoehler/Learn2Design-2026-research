"""Write jobs.txt: one shell command per Galvani job for the O6 campaign (protocol 2026-10-25).

    .venv/bin/python -m lab.transfer.o6_qaoa.make_jobs > lab/transfer/o6_qaoa/jobs.txt

Cells of one (depth, test graph) are grouped by seeds so that every job stays below
JOB_H_TARGET estimated hours (with the cluster margin). Also checks test != archive graphs.
"""

from __future__ import annotations

import sys

from .arms import ARMS
from .instances import archive_specs, graph_key, instance, test_specs

DEPTHS = (6, 8, 10)
ARCHIVE, ARCHIVE_SHARD, FACTORY_BUDGET = 48, 4, 32_000   # one graph of each size 12-18 per shard
TEST, SEEDS, BUDGET = 24, 5, 16_000
REF_CHAINS, REF_STEPS, REF_SHARD = 32, 2000, 2
ROOT = "lab/transfer/o6_qaoa/campaign"
PY = "$PY"  # submit_stages.sh exports PY; set PY=<remote repo>/.venv/bin/python (jax, numpy)
ENV = "OMP_NUM_THREADS=4 JAX_PLATFORMS=cpu"
# Measured on the laptop (Apple M-series, Oct 25, load 8-15 from other sessions), batch 8, value+gradient:
# ms per evaluation per layer for n = 12, 14, 16, 18 (p = 6 and 10 bracket these). Margin 2x for the cluster.
MS_PER_LAYER = {12: 0.55, 14: 2.0, 16: 6.8, 18: 25.0}
MARGIN, JOB_H_TARGET = 2.0, 6.0


def eval_h(n: int, p: int, evals: float) -> float:
    return evals * MS_PER_LAYER[n] * p / 1000 * MARGIN / 3600


def seed_groups(n: int, p: int) -> list[tuple[int, int]]:
    per_seed = eval_h(n, p, len(ARMS) * BUDGET)
    k = max(1, min(SEEDS, int(JOB_H_TARGET // per_seed)))
    return [(s, min(SEEDS, s + k) - 1) for s in range(0, SEEDS, k)]


def main() -> int:
    arch, test = archive_specs(ARCHIVE), test_specs(TEST)
    assert not {graph_key(s) for s in test} & {graph_key(s) for s in arch}, "test graph isomorphic to archive"
    lines = [
        "# O6 QAOA MaxCut transfer testbed: Galvani job list (Oct 25, 2026). NOT SUBMITTED; the user decides.",
        "# Protocol: docs/research/2026-10-25-o6-qaoa-protocol.md. One command per line; '#' = comment.",
        "# Run from the checkout root with PY = <root>/.venv/bin/python (numpy + jax with x64; no quantum SDK).",
        "# CPU-only JAX (statevectors 2^12-2^18, batches 4-48). Slurm as F2/O2: partitions v100-galvani,2080-galvani,",
        "#   partition QoS (gpunormal; do not pass --qos), --gres=gpu:1 left idle, 4 CPUs, 16G, --time=16:00:00, e.g.",
        "#   PY=... GRES=gpu:1 CPUS=4 MEM=16G TIME=16:00:00 EXCLUDE=galvani-cn[060,201,207,213,232,241] \\",
        "#   lab/transfer/submit_stages.sh <remote root> o6 v100-galvani,2080-galvani lab/transfer/o6_qaoa/jobs.txt",
        f"# Estimates: laptop ms/eval/layer {MS_PER_LAYER} x {MARGIN} margin; target <= {JOB_H_TARGET} h per job.",
        "# Stages: A (archive shards + test references, independent) -> B (merge) -> C (test runs, independent).",
        "# Every job is resumable (skips finished graphs/cells). Gate (protocol): depths 6, 8, 10 all passed.",
    ]
    total, njobs, worst = 0.0, 0, 0.0
    fac = [sum(eval_h(instance(s)["n"], p, FACTORY_BUDGET) for s in arch[k:k + ARCHIVE_SHARD])
           for p in DEPTHS for k in range(0, ARCHIVE, ARCHIVE_SHARD)]
    lines.append(f"# STAGE A: archive, {ARCHIVE} graphs (n 12-18) per depth, restarts pipeline, budget {FACTORY_BUDGET};"
                 f" {ARCHIVE // ARCHIVE_SHARD} shards per depth, est. <= {max(fac):.1f} h each.")
    for p in DEPTHS:
        for k in range(0, ARCHIVE, ARCHIVE_SHARD):
            lines.append(f"{ENV} {PY} -m lab.transfer.o6_qaoa.factory --depth {p} --count {ARCHIVE} --start {k} "
                         f"--shard-size {ARCHIVE_SHARD} --budget {FACTORY_BUDGET} "
                         f"--out {ROOT}/archive-p{p}-shard{k // ARCHIVE_SHARD:02d}.jsonl")
    total, njobs, worst = sum(fac), len(fac), max(fac)
    lines.append(f"#   (still stage A) references: cold chains on the {TEST} test graphs, {REF_CHAINS} x {REF_STEPS} steps.")
    for p in DEPTHS:
        for k in range(0, TEST, REF_SHARD):
            h = sum(eval_h(instance(s)["n"], p, REF_CHAINS * REF_STEPS) for s in test[k:k + REF_SHARD])
            total, njobs, worst = total + h, njobs + 1, max(worst, h)
            lines.append(f"{ENV} {PY} -m lab.transfer.o6_qaoa.landscape --family test --count {TEST} --start {k} "
                         f"--shard-size {REF_SHARD} --depth {p} --chains {REF_CHAINS} --steps {REF_STEPS} "
                         f"--out {ROOT}/reference/ref-p{p}-shard{k // REF_SHARD:02d}.json")
    lines += ["# STAGE B: merge (seconds)", f"cat {ROOT}/archive-p*-shard*.jsonl > {ROOT}/archive.jsonl"]
    njobs += 1
    lines.append(f"# STAGE C: {TEST} test graphs (n 12/14/16) x {len(ARMS)} arms x {SEEDS} seeds x {len(DEPTHS)} depths = "
                 f"{TEST * len(ARMS) * SEEDS * len(DEPTHS)} runs, budget {BUDGET}; seeds grouped per job by cost.")
    for p in DEPTHS:
        for i, spec in enumerate(test):
            n = instance(spec)["n"]
            for lo, hi in seed_groups(n, p):
                h = eval_h(n, p, len(ARMS) * BUDGET * (hi - lo + 1))
                total, njobs, worst = total + h, njobs + 1, max(worst, h)
                lines.append(f"{ENV} {PY} -m lab.transfer.o6_qaoa.shard --depth {p} --test-count {TEST} "
                             f"--test-indices {i} --seeds {lo}-{hi} --arms {','.join(ARMS)} --budget {BUDGET} "
                             f"--library {ROOT}/archive.jsonl --out-root {ROOT}/runs")
    lines += ["# AFTER C (laptop, seconds): summaries by the predeclared readouts, one per depth"]
    lines += [f"#   {PY} -m lab.transfer.o6_qaoa.summarise --runs {ROOT}/runs --reference {ROOT}/reference "
              f"--depth {p} --out {ROOT}/summary-p{p}.json" for p in DEPTHS]
    lines.append(f"# TOTAL: {njobs} jobs, ~{total:.0f} job-hours with the {MARGIN}x margin; max per job ~{worst:.1f} h.")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Write jobs.txt: one shell command per job for the O4 campaign (protocol 2026-10-21).

    .venv-o4/bin/python -m lab.transfer.o4_esqueranto.make_jobs > lab/transfer/o4_esqueranto/jobs.txt

Also verifies that no test spec duplicates an archive spec.
"""

from __future__ import annotations

import sys

from .instances import archive_specs, test_specs

ARCHIVE, ARCHIVE_SHARDS, FACTORY_BUDGET = 48, 8, 48_000
TEST, SEED_SHARDS, BUDGET = 24, (("0-2", 3), ("3-4", 2)), 24_000
REF_CHAINS, REF_STEPS, REF_SHARDS = 40, 3000, 12
ROOT = "lab/transfer/o4_esqueranto/campaign"
PY = "$PY"  # submit_stages.sh exports PY; set PY=<remote repo>/.venv-o4/bin/python
TPL = "--modes 3 --cutoff 24 --displaced"
# Measured on the laptop (Apple M-series, Oct 21) under heavy contention from other jobs (load
# average 100-400 on 14 cores): 70-110 evaluations/s per process at cutoff 24 (value + gradient,
# batches 4-48), so EVAL_S is conservative. COMPILE_S per process and herald pattern (~50 s per batch
# shape and scan length, plus inspection at cutoff 32 and eta 0.95); INSPECT_S per stored design.
EVAL_S, COMPILE_S, INSPECT_S, CLUSTER_SLOWDOWN = 1 / 100, 600, 60, 2.0


def hours(evals: float, designs: int, patterns: int = 1) -> float:
    return (evals * EVAL_S + designs * INSPECT_S + patterns * COMPILE_S) * CLUSTER_SLOWDOWN / 3600


def main() -> int:
    test_specs(TEST, archive=archive_specs(ARCHIVE))
    per = ARCHIVE // ARCHIVE_SHARDS
    fac_h = hours(per * FACTORY_BUDGET, per, patterns=3)
    ref_per = TEST // REF_SHARDS
    ref_h = hours(ref_per * REF_CHAINS * REF_STEPS, 0, patterns=2)
    seeds_max = max(n for _, n in SEED_SHARDS)
    runs_per_job = 4 * seeds_max
    job_h = hours(runs_per_job * BUDGET, runs_per_job)
    total_h = ARCHIVE_SHARDS * fac_h + REF_SHARDS * ref_h + TEST * sum(
        hours(4 * n * BUDGET, 4 * n) for _, n in SEED_SHARDS)
    n_seeds = sum(n for _, n in SEED_SHARDS)
    lines = [
        "# O4 esQueranto heralded-state transfer testbed: Galvani job list (Oct 21, 2026).",
        "# Protocol: docs/research/2026-10-21-o4-esqueranto-protocol.md. One command per line; '#' = comment.",
        "# Run every command from the checkout root with PY = <root>/.venv-o4/bin/python (uv venv --python 3.12;",
        "#   uv pip install esQueranto==0.1.0 jax==0.7.2 jaxlib==0.7.2 numpy scipy pytest). submit_stages.sh exports PY.",
        "# CPU-only (kets of 2,925 amplitudes in batches of 4-48; GPU launch overhead dominates).",
        "# RESOURCES per job: 4 CPU cores, 8 GB RAM, no GPU (--cpus-per-task=4 --mem=8G --time=04:00:00).",
        "#   Estimates below include a 2x cluster margin over a contended-laptop measurement.",
        "# Stages in order: A (archive shards + test-instance references, independent) -> B (merge)",
        "#   -> C (test runs, independent). Every job is resumable (skips finished instances/cells).",
        f"# STAGE A: archive, {ARCHIVE} mixed instances (cat/gkp/on) in {ARCHIVE_SHARDS} shards, restarts arm,",
        f"#   budget {FACTORY_BUDGET} evaluations each; est. {fac_h:.1f} h per shard.",
    ]
    for k in range(ARCHIVE_SHARDS):
        lines.append(f"{PY} -m lab.transfer.o4_esqueranto.factory {TPL} --count {ARCHIVE} --start {k * per} "
                     f"--shard-size {per} --budget {FACTORY_BUDGET} --out {ROOT}/archive-shard{k}.jsonl")
    lines.append(f"#   (still stage A) references: cold landscape on the {TEST} test instances, {REF_CHAINS} chains x "
                 f"{REF_STEPS} steps; est. {ref_h:.1f} h per shard of {ref_per}.")
    for k in range(REF_SHARDS):
        lines.append(f"{PY} -m lab.transfer.o4_esqueranto.landscape {TPL} --family test "
                     f"--count {TEST} --start {k * ref_per} --shard-size {ref_per} --chains {REF_CHAINS} "
                     f"--steps {REF_STEPS} --out {ROOT}/reference/ref-shard{k:02d}.json")
    lines += ["# STAGE B: merge (seconds)",
              f"cat {ROOT}/archive-shard*.jsonl > {ROOT}/archive.jsonl",
              f"# STAGE C: {TEST} test instances x 4 arms x {n_seeds} seeds = {TEST * 4 * n_seeds} runs, budget {BUDGET}",
              f"#   evaluations each; two jobs per test instance (seeds 0-2 and 3-4; <= {runs_per_job} runs,",
              f"#   est. <= {job_h:.1f} h)."]
    for i in range(TEST):
        for seeds, _ in SEED_SHARDS:
            lines.append(f"{PY} -m lab.transfer.o4_esqueranto.shard {TPL} --test-count {TEST} --test-indices {i} "
                         f"--seeds {seeds} --arms cold,restarts,library,shuffled --budget {BUDGET} "
                         f"--library {ROOT}/archive.jsonl --out-root {ROOT}/runs")
    lines += [
        "# AFTER C (laptop, seconds): summary by the predeclared rule",
        f"#   {PY} -m lab.transfer.o4_esqueranto.summarise --runs {ROOT}/runs --reference {ROOT}/reference "
        f"--out {ROOT}/summary.json",
        f"# TOTAL: {ARCHIVE_SHARDS + REF_SHARDS + 1 + TEST * len(SEED_SHARDS)} jobs, ~{total_h:.0f} job-hours with the 2x margin "
        f"(4 cores each); max per job ~{max(fac_h, ref_h, job_h):.1f} h.",
    ]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Write jobs.txt: one shell command per job for the O3 campaign (protocol 2026-10-20).

    .venv-o3/bin/python -m lab.transfer.o3_pytheus.make_jobs > lab/transfer/o3_pytheus/jobs.txt

Also verifies that no test target duplicates an archive target.
"""

from __future__ import annotations

import sys

from .instances import archive_specs, test_specs
from .objective import Vocabulary, use_float64

N, D = 8, 3
ARCHIVE, ARCHIVE_SHARDS, FACTORY_BUDGET = 48, 4, 200_000
TEST, SEEDS, BUDGET = 24, "0-4", 100_000
ROOT = "lab/transfer/o3_pytheus/campaign"
PY = "$REPO/.venv-o3/bin/python"
# Measured on an Apple M-series laptop CPU (Oct 20): ~110 s per 100k-evaluation run, compile
# amortised; factory instances stop at F >= 0.99999 after ~2-3k evaluations or run 200k (~250 s).
RUN_S, FACTORY_HARD_S, FACTORY_EASY_S, CLUSTER_SLOWDOWN = 110, 250, 5, 2.0


def main() -> int:
    use_float64()
    vocab = Vocabulary(N, D)
    test_specs(vocab, TEST, archive=archive_specs(vocab, ARCHIVE))
    per = ARCHIVE // ARCHIVE_SHARDS
    runs_per_job = 4 * 5
    job_h = runs_per_job * RUN_S * CLUSTER_SLOWDOWN / 3600
    fac_h = per * FACTORY_HARD_S * CLUSTER_SLOWDOWN / 3600
    total_h = (TEST * runs_per_job * RUN_S + ARCHIVE * 0.3 * FACTORY_HARD_S
               + ARCHIVE * 0.7 * FACTORY_EASY_S) / 3600
    lines = [
        "# O3 PyTheus quantum-optics transfer testbed: Galvani job list (Oct 20, 2026).",
        "# Protocol: docs/research/2026-10-20-o3-pytheus-protocol.md. One command per line; '#' = comment.",
        "# Set REPO=<checkout root> and run every command from $REPO. Python: $REPO/.venv-o3 (uv venv",
        "#   --python 3.11; uv pip install pytheusQ==1.2.21 jax==0.10.2 numpy pytest). CPU-only: the batches",
        "#   are 4-48 states of 3^8 amplitudes, GPU launch overhead dominates. Request 4 cores, 4 GB RAM.",
        "# Stages in order: A (archive shards, independent) -> B (merge) -> C (test runs, independent).",
        f"# STAGE A: archive, {ARCHIVE} instances in {ARCHIVE_SHARDS} shards, restarts arm, budget {FACTORY_BUDGET},",
        f"#   stop at F >= 0.99999. Worst case (every instance runs the full budget) ~{fac_h:.1f} h per shard.",
    ]
    for k in range(ARCHIVE_SHARDS):
        lines.append(f"{PY} -m lab.transfer.o3_pytheus.factory --n {N} --d {D} --count {ARCHIVE} "
                     f"--start {k * per} --shard-size {per} --budget {FACTORY_BUDGET} "
                     f"--out {ROOT}/archive-shard{k}.jsonl")
    lines += ["# STAGE B: merge (seconds)",
              f"cat {ROOT}/archive-shard*.jsonl > {ROOT}/archive.jsonl",
              f"# STAGE C: {TEST} test instances x 4 arms x 5 seeds = {TEST * runs_per_job} runs, budget {BUDGET}",
              f"#   evaluations each; one job per test instance ({runs_per_job} runs, est. {job_h:.1f} h with a",
              "#   2x cluster-CPU margin). Jobs are resumable: rerunning skips cells with a result.json."]
    for i in range(TEST):
        lines.append(f"{PY} -m lab.transfer.o3_pytheus.shard --n {N} --d {D} --test-count {TEST} "
                     f"--test-indices {i} --seeds {SEEDS} --arms cold,restarts,library,shuffled "
                     f"--budget {BUDGET} --threshold 0.999 --library {ROOT}/archive.jsonl "
                     f"--out-root {ROOT}/runs")
    lines += [
        f"# TOTAL: {ARCHIVE_SHARDS + TEST} jobs, ~{total_h:.0f} CPU-core-hours at laptop speed "
        f"(~{total_h * CLUSTER_SLOWDOWN:.0f} h with the 2x margin);",
        "#   max per job ~" + f"{max(job_h, fac_h):.1f} h. Results: {ROOT}/runs/<arm>/t<idx>/s<seed>/result.json.",
    ]
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())

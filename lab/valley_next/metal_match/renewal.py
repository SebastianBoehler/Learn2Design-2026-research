"""Reopen a weak search with the source library while retaining the two incumbents."""

import numpy as np

from lab.valley.starts import FUSED, load_pool, orbit, transfer


OFFSET = 1000


def transfer_ids(loss):
    if loss.shape != (256,) or not np.isfinite(loss).all():
        raise ValueError("Expected 256 finite screening losses")
    return np.argsort(loss[64:], kind="stable")[:8] + 64


def needs_pool(best):
    return best > -0.3


def source_pool(problem, expected_digest):
    path = FUSED / "data/assets/lib-v6.json"
    entries, receipt = load_pool(path, 208, orbit(problem.topology_string))
    if receipt["sha256"] != expected_digest:
        raise ValueError("Source library differs from the bank's provenance")
    starts = np.stack(
        [
            transfer(entry["kv"], problem.optimization_pairs, problem.bounds, turns=turn)
            for entry in entries
            for turn in range(4)
        ]
    )
    return starts

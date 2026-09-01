"""Run one frozen EXP-072 task and bypass nondeterministic JAX interpreter teardown."""

from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections.abc import Callable

from lab.experiments.exp072 import protocol
from lab.experiments.exp072.identity import EXPECTED
from lab.experiments.exp072.runner import run


def _validate(row: dict, topology_seed: int, optimizer_seed: int, seconds: int, arm: str) -> None:
    expected_source = EXPECTED.read_text(encoding="utf-8").strip()
    checks = (
        (row.get("experiment") == protocol.EXPERIMENT, "experiment identity"),
        (row.get("topology_seed") == topology_seed, "topology seed"),
        (row.get("optimizer_seed") == optimizer_seed, "optimizer seed"),
        (row.get("budget_seconds") == seconds, "budget"),
        (row.get("arm") == arm, "arm"),
        (row.get("campaign_source_fingerprint") == expected_source, "source fingerprint"),
        (row.get("status") == "success", "lifecycle"),
        (row.get("strict_clock_ok") is True, "strict clock"),
        (row.get("preclock_eval_count") == 0, "preclock evaluation"),
        (row.get("retained_finite_feasible") is True, "finite feasible archive"),
    )
    for valid, label in checks:
        if not valid:
            raise RuntimeError(f"durable EXP-072 row failed {label} validation")
    loss = row.get("best_feasible_loss")
    if isinstance(loss, bool) or not isinstance(loss, (int, float)) or not math.isfinite(loss):
        raise RuntimeError("durable EXP-072 row lacks finite best feasible loss")


def run_main(
    *,
    topology_seed: int,
    optimizer_seed: int,
    seconds: int,
    arm: str,
    run_task: Callable[..., dict] = run,
    write_line: Callable[[str], object] | None = None,
    hard_exit: Callable[[int], object] = os._exit,
) -> None:
    row = run_task(
        topology_seed=topology_seed,
        optimizer_seed=optimizer_seed,
        seconds=seconds,
        arm=arm,
    )
    _validate(row, topology_seed, optimizer_seed, seconds, arm)
    payload = json.dumps(row, allow_nan=False, sort_keys=True)
    if write_line is None:
        sys.stdout.write(payload + "\n")
        sys.stdout.flush()
    else:
        write_line(payload)
    hard_exit(0)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--topology-seed", type=int, required=True)
    parser.add_argument("--optimizer-seed", type=int, required=True)
    parser.add_argument("--seconds", type=int, required=True)
    parser.add_argument("--arm", choices=protocol.ARMS, required=True)
    run_main(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()

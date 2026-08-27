"""Bounded remote stage scheduling and durable EXP-069 progress events."""

from __future__ import annotations

import time

from lab.campaigns.events import append_event

from .protocol import arm_order


def run_topology_stages(
    seed: int,
    *,
    pod_id: str,
    source: str,
    timeout_seconds: int,
    progress_path,
    run,
    sync,
    validate,
) -> None:
    deadline = time.monotonic() + timeout_seconds
    stages = (("prefix", None), *(('tail', arm) for arm in arm_order(seed)))
    for stage, arm in stages:
        remaining = int(deadline - time.monotonic())
        if remaining < 1:
            raise TimeoutError(f"topology {seed} exceeded its exact guard")
        try:
            run(stage, arm, remaining)
        except Exception as run_error:
            try:
                sync()
                validate(stage, arm)
            except Exception as recovery_error:
                raise RuntimeError(
                    f"stage {stage}/{arm} failed and salvage failed: "
                    f"run={run_error}; salvage={recovery_error}"
                ) from run_error
        else:
            sync()
            validate(stage, arm)
        append_event(
            progress_path,
            {
                "event": "stage_synced",
                "pod_id": pod_id,
                "topology_seed": seed,
                "stage": stage,
                "arm": arm,
                "source_fingerprint": source,
            },
        )

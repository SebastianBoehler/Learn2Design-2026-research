"""Frozen scientific protocol for EXP-081 M0 calibration."""

from __future__ import annotations

EXPERIMENT = "EXP-081-m0-submission48-repeat-calibration"
TOPOLOGY_SEED = 320
OPTIMIZER_SEED = 75101
REPLICATES = (0, 1, 2)
BUDGET_SECONDS = 300
CONTROL = "submission48-archive20-archive60"
CONTROL_SOURCE_SHA256 = "97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8"
EXPECTED_BASE_HASH = "7336b798e0c6f3504af1158f6b8c3bfc903362cb0cb9281d7cb94ac005e9b35e"
EXPECTED_FORK_STATE = "f0c4dcd485020d38e6d8c7d0e131979f3a24f91758dcfe092d9ade39bbd74479"
EXPECTED_EVALUATOR = "96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68"
EXPECTED_DEVICE_KIND = "NVIDIA A100-PCIE-40GB"
DECISION = "measurement_calibration_only"


def task_id(replicate: int) -> str:
    if replicate not in REPLICATES:
        raise ValueError("replicate is outside the frozen EXP-081 matrix")
    return (
        f"exp081-topology{TOPOLOGY_SEED}-optimizer{OPTIMIZER_SEED}" f"-submission48-repeat{replicate}-{BUDGET_SECONDS}s"
    )


def task_matrix() -> tuple[tuple[int, int, int], ...]:
    return tuple((TOPOLOGY_SEED, OPTIMIZER_SEED, replicate) for replicate in REPLICATES)

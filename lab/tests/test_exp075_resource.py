from __future__ import annotations

import pytest

from lab.experiments.exp075 import protocol, resource


def _offer() -> dict:
    return {
        "gpuId": resource.GPU_ID,
        "displayName": resource.GPU_DISPLAY,
        "available": True,
        "secureCloud": True,
        "securePricePerHr": resource.GPU_RATE,
        "dataCenterAvailability": [
            {"dataCenterId": "US-MD-1", "stockStatus": "high"},
        ],
    }


def test_hard_window_fits_approved_cost_and_scored_matrix() -> None:
    assert resource.maximum_campaign_cost() <= 5.50
    assert resource.POD_WINDOW_SECONDS == 12_000
    assert resource.SCORED_SECONDS == len(protocol.ordered_tasks()) * 600 == 8_400


def test_live_gate_preserves_balance_floor_with_zero_active_pods() -> None:
    result = resource.validate_live_gate(
        {"clientBalance": 21.720501745, "currentSpendPerHr": 0.03},
        [_offer()],
        [],
    )

    assert result["maximum_campaign_cost"] <= 5.50
    assert result["projected_balance"] > 4.0
    assert result["active_pod_count"] == 0


def test_live_gate_stops_on_any_preexisting_pod() -> None:
    with pytest.raises(RuntimeError, match="requires zero active pods"):
        resource.validate_live_gate(
            {"clientBalance": 21.720501745, "currentSpendPerHr": 1.62},
            [_offer()],
            [{"id": "other", "name": "unrelated"}],
        )


def test_create_arguments_bind_secure_exact_gpu_and_provider_deadline() -> None:
    command = resource.create_arguments(resource.hard_deadline())

    assert command[command.index("--cloud-type") + 1] == "SECURE"
    assert command[command.index("--gpu-id") + 1] == resource.GPU_ID
    assert command[command.index("--name") + 1] == resource.POD_NAME
    assert "--terminate-after" in command

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from lab.active_trajectory.weights import load_weights
from lab.experiments.exp068.preflight import build_preregistration, run_preflight
from lab.experiments.exp068.gpu_preflight import run_loaded_preflight
from lab.experiments.exp068.protocol import OPTIMIZER_SEED, TOPOLOGY_SEEDS


def test_preregistration_freezes_zero_evaluation_contract() -> None:
    payload = build_preregistration("a" * 64, "b" * 64)
    assert payload["objective_evaluations"] == 0
    assert payload["topology_seeds"] == list(range(178, 198))
    assert payload["optimizer_seed"] == 69101
    assert payload["schedule"] == {"prefix": 0.2, "explore": 0.4, "refine": 0.4}
    assert payload["online_update"] == {
        "learning_rate": 0.0001,
        "max_updates_per_trajectory": 1,
        "gradient_norm_cap": 1.0,
    }


def test_preflight_is_deterministic_and_loads_exact_weights(tmp_path: Path) -> None:
    output = tmp_path / "preregistration.json"
    first = run_preflight(output)
    first_bytes = output.read_bytes()
    second = run_preflight(output)
    assert first == second
    assert output.read_bytes() == first_bytes
    assert first["objective_evaluations"] == 0
    assert first["synthetic_probe"]["sample_count"] == 32
    assert first["synthetic_probe"]["online_update_finite"] is True
    weights = tmp_path / "initial_weights.npz"
    assert hashlib.sha256(weights.read_bytes()).hexdigest() == first["weight_sha256"]
    _, metadata = load_weights(weights, first["weight_sha256"])
    assert metadata["experiment"] == "EXP-068-active-trajectory-preflight"


def test_protocol_separates_topology_and_optimizer_seeds() -> None:
    assert TOPOLOGY_SEEDS == tuple(range(178, 198))
    assert OPTIMIZER_SEED == 69101
    assert OPTIMIZER_SEED not in TOPOLOGY_SEEDS


def test_device_preflight_loads_frozen_bytes_instead_of_regenerating(tmp_path: Path) -> None:
    local = run_preflight(tmp_path / "preregistration.json")
    device = run_loaded_preflight(
        tmp_path / "initial_weights.npz",
        local["weight_sha256"],
        local["source_sha256"],
    )
    assert device["objective_evaluations"] == 0
    assert device["weight_sha256"] == local["weight_sha256"]
    assert device["source_sha256"] == local["source_sha256"]
    assert device["synthetic_probe"]["online_update_finite"] is True


def test_preregistration_json_is_strict_and_canonical(tmp_path: Path) -> None:
    output = tmp_path / "probe.json"
    payload = run_preflight(output)
    assert json.loads(output.read_text(encoding="utf-8")) == payload
    assert output.read_text(encoding="utf-8").endswith("\n")

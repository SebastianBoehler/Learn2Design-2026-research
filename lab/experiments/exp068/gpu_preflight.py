"""Replay exact frozen EXP-068 weights on GPU without constructing an Objective."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import jax

from lab.active_trajectory.features import FEATURE_NAMES
from lab.active_trajectory.model import online_update
from lab.active_trajectory.weights import load_weights

from .preflight import _checkpoint_probe, _source_fingerprint, _synthetic_batch


def run_loaded_preflight(
    weights: Path, expected_weight_sha256: str, expected_source_sha256: str
) -> dict[str, object]:
    """Exercise the uploaded canonical weights; never regenerate them on device."""
    source = _source_fingerprint()
    if source != expected_source_sha256:
        raise RuntimeError(f"EXP-068 source mismatch: expected {expected_source_sha256}, got {source}")
    params, metadata = load_weights(weights, expected_weight_sha256)
    if metadata.get("feature_dim") != len(FEATURE_NAMES):
        raise RuntimeError("frozen weights use the wrong feature dimension")
    batch, sample_count = _synthetic_batch(params)
    _, loss, grad_norm = online_update(params, batch)
    return {
        "schema_version": 1,
        "experiment": "EXP-068-exact-weight-gpu-preflight",
        "objective_evaluations": 0,
        "source_sha256": source,
        "weight_sha256": expected_weight_sha256,
        "runtime": {"jax_backend": jax.default_backend(), "jax_version": jax.__version__},
        "synthetic_probe": {
            "sample_count": sample_count,
            "online_update_finite": math.isfinite(float(loss)) and math.isfinite(float(grad_norm)),
            "checkpoint_fingerprint": _checkpoint_probe(source),
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--weights", type=Path, required=True)
    parser.add_argument("--expected-weight", required=True)
    parser.add_argument("--expected-source", required=True)
    args = parser.parse_args()
    payload = run_loaded_preflight(args.weights, args.expected_weight, args.expected_source)
    print(json.dumps(payload, allow_nan=False, sort_keys=True), flush=True)


if __name__ == "__main__":
    main()

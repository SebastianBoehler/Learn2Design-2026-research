"""Zero-evaluation GPU and source preflight for EXP-074."""

from __future__ import annotations

import argparse
from pathlib import Path

import jax

from lab.experiments.exp069.io import write_json
from lab.experiments.exp072.runner import _initial_params

from . import protocol
from .identity import require_source
from .runner import _objective


def run(output: Path) -> dict:
    source = require_source()
    objective = _objective(protocol.SCALING_TOPOLOGY_SEEDS[0], protocol.SCALING_SECONDS)
    params = _initial_params(objective, protocol.SCALING_OPTIMIZER_SEED)
    row = {
        "status": "success",
        "campaign_source_fingerprint": source,
        "backend": jax.devices()[0].platform,
        "device": str(jax.devices()[0]),
        "preclock_eval_count": int(objective.eval_count),
        "n_params": int(params.size),
    }
    if row["backend"] != "gpu" or row["preclock_eval_count"] != 0:
        raise RuntimeError(f"GPU zero-evaluation preflight failed: {row}")
    write_json(output, row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    run(parser.parse_args().output)


if __name__ == "__main__":
    main()

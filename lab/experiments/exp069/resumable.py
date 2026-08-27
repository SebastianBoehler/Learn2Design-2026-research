"""Validate partial EXP-069 result trees before resume or synchronization."""

from __future__ import annotations

from pathlib import Path

import numpy as np

from lab.active_trajectory.checkpoint import load_checkpoint
from lab.active_trajectory.protocol import ACTIONS
from lab.active_trajectory.runtime import make_transform

from .evidence import load_prefix, require_existing_tail
from .io import read_json
from .protocol import OPTIMIZER_SEED, TAIL_SECONDS, TOPOLOGY_SEEDS
from .validation import validate_tail_replay


def _files(directory: Path) -> set[str]:
    return {path.relative_to(directory).as_posix() for path in directory.rglob("*") if path.is_file()}


def validate(source: str, results: Path) -> dict[str, object]:
    root = Path(results)
    if not root.exists():
        return {"topology_seeds": [], "complete_topology_seeds": [], "completed_stages": 0}
    if not root.is_dir():
        raise ValueError("results path is not a directory")
    completed, seeds, complete_seeds = 0, [], []
    for topology in sorted(root.iterdir()):
        if not topology.is_dir() or not topology.name.startswith("topology"):
            raise ValueError(f"unexpected result entry: {topology.name}")
        try:
            seed = int(topology.name.removeprefix("topology"))
        except ValueError as error:
            raise ValueError(f"invalid topology result: {topology.name}") from error
        if seed not in TOPOLOGY_SEEDS:
            raise ValueError(f"topology seed is outside EXP-069: {seed}")
        optimizer = topology / f"optimizer{OPTIMIZER_SEED}"
        if {path.name for path in topology.iterdir()} != {optimizer.name} or not optimizer.is_dir():
            raise ValueError(f"unexpected optimizer result tree: {topology.name}")
        allowed = {"fork_state", "prefix.json", *(f"tail-{arm}.json" for arm in ACTIONS)}
        names = {path.name for path in optimizer.iterdir()}
        if not {"fork_state", "prefix.json"}.issubset(names) or not names <= allowed:
            raise ValueError(f"unexpected result files: {optimizer}")
        fork = optimizer / "fork_state"
        manifest = read_json(fork / "manifest.json")
        expected_fork = {"manifest.json", *(entry["name"] for entry in manifest["files"])}
        if _files(fork) != expected_fork:
            raise ValueError(f"unexpected checkpoint file: {fork}")
        params = np.load(fork / "params.npy", allow_pickle=False)
        checkpoint = load_checkpoint(fork, make_transform().init(params))
        if checkpoint.fingerprint != manifest["state_fingerprint"]:
            raise ValueError("checkpoint fingerprint changed")
        prefix = load_prefix(optimizer / "prefix.json", source, manifest)
        completed += 1
        common = {
            key: prefix[key]
            for key in (
                "experiment",
                "topology_seed",
                "optimizer_seed",
                "campaign_source_fingerprint",
                "artifact_sha256",
                "dataset_sha256",
                "problem_spec_sha256",
                "public_contract_sha256",
                "base_hash",
                "fork_state_fingerprint",
            )
        }
        complete_arms = 0
        for arm in ACTIONS:
            path = optimizer / f"tail-{arm}.json"
            if path.is_file():
                row = read_json(path)
                require_existing_tail(row, common | {"stage": "tail", "arm": arm}, TAIL_SECONDS)
                validate_tail_replay(row, arm)
                completed += 1
                complete_arms += 1
        if complete_arms == len(ACTIONS):
            complete_seeds.append(seed)
        seeds.append(seed)
    return {
        "topology_seeds": seeds,
        "complete_topology_seeds": complete_seeds,
        "completed_stages": completed,
    }

"""Disjoint local and remote evidence paths for EXP-076R."""

from pathlib import Path

from .authority import ROOT
from . import protocol

RUN_ROOT = ROOT / "run_data/exp076r_public_naadam"
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp076r")
REMOTE_TASK_ROOT = Path("/workspace/.l2d-exp076r-tasks")
REMOTE_CACHE_ROOT = Path("/workspace/.jax-cache/exp076r")


def local_output_path(*task: object) -> Path:
    """Map a frozen runner result into the disjoint retry evidence tree."""
    topology, optimizer, replicate, arm, population = task
    protocol.task_id(topology, optimizer, replicate, arm, population)
    return (RUN_ROOT / "results" / f"topology{topology}" / f"optimizer{optimizer}"
            / f"replicate{replicate}" / f"arm-{arm}-p{population}.json")


def frozen_remote_output_path(*task: object) -> Path:
    topology, optimizer, replicate, arm, population = task
    protocol.task_id(topology, optimizer, replicate, arm, population)
    return (REMOTE_ROOT / "run_data/exp076_public_naadam/results" / f"topology{topology}"
            / f"optimizer{optimizer}" / f"replicate{replicate}"
            / f"arm-{arm}-p{population}.json")


def remote_path(local: Path) -> Path:
    return REMOTE_ROOT / local.relative_to(ROOT)

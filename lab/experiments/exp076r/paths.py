"""Disjoint local and remote evidence paths for EXP-076R."""

from pathlib import Path

from lab.experiments.exp076.identity import ROOT
from lab.experiments.exp076.runner import output_path as frozen_output_path

RUN_ROOT = ROOT / "run_data/exp076r_public_naadam"
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp076r")
REMOTE_TASK_ROOT = Path("/workspace/.l2d-exp076r-tasks")
REMOTE_CACHE_ROOT = Path("/workspace/.jax-cache/exp076r")


def local_output_path(*task: object) -> Path:
    """Map a frozen runner result into the disjoint retry evidence tree."""
    frozen = frozen_output_path(*task)
    suffix = frozen.relative_to(ROOT / "run_data/exp076_public_naadam/results")
    return RUN_ROOT / "results" / suffix


def remote_path(local: Path) -> Path:
    return REMOTE_ROOT / local.relative_to(ROOT)

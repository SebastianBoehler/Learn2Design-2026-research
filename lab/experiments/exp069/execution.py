"""Remote preparation, GPU preflight, and per-topology EXP-069 execution."""

from __future__ import annotations

import json
from pathlib import Path

from .identity import ROOT
from .protocol import OPTIMIZER_SEED
from .remote import command, rsync_ssh, ssh, sync_tree
from .resumable import validate as validate_resumable
from .runner import ARTIFACT, RESULTS
from .stages import run_topology_stages


KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp069s")
REMOTE_PYTHON = REMOTE_VENV / "bin/python"
PROGRESS = ROOT / "run_data/exp069s_action_viability/campaign-progress.jsonl"
EXP068_WEIGHTS = ROOT / "run_data/exp068_active_trajectory_preflight/initial_weights.npz"


def _rsync(info: dict, source: Path, destination: Path) -> None:
    if source.is_dir():
        src, dst = f"{source}/", f"root@{info['ssh']['ip']}:{destination}/"
    else:
        ssh(info, KEY, f"mkdir -p {destination.parent}")
        src, dst = str(source), f"root@{info['ssh']['ip']}:{destination}"
    command(
        ["rsync", "-rtz", "--exclude", "__pycache__", "-e", rsync_ssh(info, KEY), src, dst],
        timeout=300,
    )


def setup_command(source: str) -> str:
    return (
        "set -e; test \"$(df -Pk / | awk 'NR==2 {print $4}')\" -ge 10485760; "
        f"if ! test -x {REMOTE_PYTHON}; then python3 -m venv {REMOTE_VENV}; fi; "
        f"{REMOTE_PYTHON} -m pip install --quiet "
        "'jax[cuda12]==0.9.0.1' 'optax==0.2.8' 'dfbench==0.3.3' "
        "'h5py==3.16.0' 'numpy==2.4.6' >/dev/null; "
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} {REMOTE_PYTHON} -c "
        f"\"from lab.experiments.exp069.identity import require_source; print(require_source('{source}'))\""
    )


def prepare_remote(info: dict, source: str) -> None:
    remote_artifact = REMOTE_ROOT / ARTIFACT.relative_to(ROOT)
    remote_weights = REMOTE_ROOT / EXP068_WEIGHTS.relative_to(ROOT)
    remote_results = REMOTE_ROOT / RESULTS.relative_to(ROOT)
    ssh(
        info,
        KEY,
        "if ! command -v rsync >/dev/null; then "
        "DEBIAN_FRONTEND=noninteractive apt-get update -qq && "
        "DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rsync >/dev/null; fi; "
        "command -v rsync",
        timeout=300,
    )
    ssh(info, KEY, f"mkdir -p {REMOTE_ROOT / 'lab'} {remote_artifact.parent}")
    _rsync(info, ROOT / "lab", REMOTE_ROOT / "lab")
    _rsync(info, ARTIFACT, remote_artifact)
    _rsync(info, EXP068_WEIGHTS, remote_weights)
    if RESULTS.exists():
        ssh(info, KEY, f"mkdir -p {remote_results}")
        _rsync(info, RESULTS, remote_results)
    ssh(info, KEY, setup_command(source), timeout=1200)


def run_gpu_preflight(info: dict, expected_source: str, expected_weight: str) -> dict:
    remote_weights = REMOTE_ROOT / EXP068_WEIGHTS.relative_to(ROOT)
    command_line = (
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} timeout 300s {REMOTE_PYTHON} "
        f"-m lab.experiments.exp068.gpu_preflight --weights {remote_weights} "
        f"--expected-source {expected_source} --expected-weight {expected_weight}"
    )
    payload = json.loads(ssh(info, KEY, command_line, timeout=330))
    if payload.get("objective_evaluations") != 0 or payload.get("runtime", {}).get("jax_backend") != "gpu":
        raise RuntimeError(f"GPU zero-evaluation preflight failed: {payload}")
    return payload


def sync_results(info: dict, source: str, seed: int | None = None) -> dict[str, object]:
    remote = REMOTE_ROOT / RESULTS.relative_to(ROOT)
    if seed is None:
        sync_tree(info, KEY, remote, RESULTS)
    else:
        sync_tree(info, KEY, remote / f"topology{seed}", RESULTS / f"topology{seed}")
    return validate_resumable(source, RESULTS)


def run_seed(info: dict, seed: int, source: str, timeout_seconds: int) -> None:
    def run(stage: str, arm: str | None, remaining: int) -> None:
        arguments = f"{stage} --topology-seed {seed} --source {source}"
        if arm is not None:
            arguments += f" --arm {arm}"
        remote_command = (
            f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} timeout {remaining}s {REMOTE_PYTHON} "
            f"-m lab.experiments.exp069.runner {arguments}"
        )
        ssh(info, KEY, remote_command, timeout=remaining + 30)

    def validate_stage(stage: str, arm: str | None) -> None:
        validate_resumable(source, RESULTS)
        directory = RESULTS / f"topology{seed}" / f"optimizer{OPTIMIZER_SEED}"
        output = directory / ("prefix.json" if stage == "prefix" else f"tail-{arm}.json")
        if not output.is_file():
            raise RuntimeError(f"synced stage is missing its accepted row: {output}")

    run_topology_stages(
        seed,
        pod_id=info["id"],
        source=source,
        timeout_seconds=timeout_seconds,
        progress_path=PROGRESS,
        run=run,
        sync=lambda: sync_results(info, source, seed),
        validate=validate_stage,
    )

"""Detached remote setup, probe, and scientific task execution for EXP-074."""

from __future__ import annotations

import json
from pathlib import Path
import shlex
import time

from lab.campaigns.remote_tasks import (
    RemoteTaskSpec,
    ResourceStatus,
    TransportError,
    run_detached_task,
)
from lab.campaigns.ssh_remote_tasks import SshRemoteTaskClient
from lab.experiments.exp069.remote import command, pod_get, rsync_ssh, ssh

from . import protocol
from .gate import _validate_task_row
from .identity import ROOT
from .runner import output_path

KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp074")
REMOTE_PYTHON = REMOTE_VENV / "bin/python"
REMOTE_TASK_ROOT = Path("/workspace/.l2d-exp074-tasks")
RUN_ROOT = ROOT / "run_data/exp074_detached_recovery"


def _remote(path: Path) -> Path:
    return REMOTE_ROOT / path.relative_to(ROOT)


def _resource_status(bound_info: dict, pod_name: str) -> ResourceStatus:
    pod_id = bound_info["id"]
    try:
        info = pod_get(pod_id)
    except Exception as error:
        try:
            matches = [
                row
                for row in json.loads(command(["runpodctl", "pod", "list"]))
                if row.get("id") == pod_id
            ]
        except Exception as list_error:
            raise TransportError(str(error)) from list_error
        if not matches:
            return ResourceStatus.ABSENT
        info = matches[0]
    if not info or info.get("id") is None:
        return ResourceStatus.ABSENT
    if info.get("id") != pod_id or info.get("name") != pod_name:
        return ResourceStatus.MISMATCH
    if info.get("runtimeStatus") in {"exited", "terminated", "stopped"}:
        return ResourceStatus.ABSENT
    if isinstance(info.get("ssh"), dict):
        bound_info["ssh"] = info["ssh"]
    return ResourceStatus.RUNNING


def _client(info: dict, pod_name: str, local_result: Path) -> SshRemoteTaskClient:
    return SshRemoteTaskClient(
        info=info,
        key=KEY,
        remote_python="python3",
        remote_root=str(REMOTE_ROOT),
        task_root=str(REMOTE_TASK_ROOT),
        local_result=local_result,
        resource_status=lambda: _resource_status(info, pod_name),
    )


def _retry_short(action, attempts: int = 3):
    for attempt in range(attempts):
        try:
            return action()
        except Exception:
            if attempt + 1 == attempts:
                raise
            time.sleep(5)
    raise AssertionError("unreachable")


def _rsync(info: dict, source: Path, destination: Path) -> None:
    src = f"{source}/" if source.is_dir() else str(source)
    dst = (
        f"root@{info['ssh']['ip']}:{destination}/"
        if source.is_dir()
        else f"root@{info['ssh']['ip']}:{destination}"
    )
    _retry_short(
        lambda: command(
            ["rsync", "-rtz", "--exclude", "__pycache__", "-e", rsync_ssh(info, KEY), src, dst],
            timeout=300,
        )
    )


def seed_remote_control_plane(info: dict) -> None:
    install_rsync = (
        "if ! command -v rsync >/dev/null; then DEBIAN_FRONTEND=noninteractive "
        "apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rsync >/dev/null; fi"
    )
    _retry_short(lambda: ssh(info, KEY, install_rsync, timeout=300))
    frozen = ROOT / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"
    _retry_short(
        lambda: ssh(
            info,
            KEY,
            f"mkdir -p {REMOTE_ROOT} {_remote(frozen).parent} {REMOTE_TASK_ROOT}",
        )
    )
    _rsync(info, ROOT / "lab", REMOTE_ROOT / "lab")
    _rsync(info, frozen, _remote(frozen))


def run_setup(info: dict, pod_name: str, source: str) -> dict:
    local = RUN_ROOT / "infrastructure/retry_setup.json"
    remote = _remote(local)
    script = (
        "set -e; "
        f"test \"$(df -Pk / | awk 'NR==2 {{print $4}}')\" -ge 10485760; "
        f"if ! test -x {REMOTE_PYTHON}; then python3 -m venv {REMOTE_VENV}; fi; "
        f"{REMOTE_PYTHON} -m pip install --quiet 'jax[cuda12]==0.9.0.1' 'optax==0.2.8' "
        "'dfbench==0.3.3' 'h5py==3.16.0' 'numpy==2.4.6' >/dev/null; "
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} {REMOTE_PYTHON} -c "
        + shlex.quote(
            "from lab.experiments.exp069.io import write_json; "
            "from lab.experiments.exp074.identity import require_source; "
            f"s=require_source('{source}'); write_json('{remote}', "
            "{'status':'success','campaign_source_fingerprint':s})"
        )
    )
    spec = RemoteTaskSpec(
        task_id="exp074r-setup",
        command=("/bin/bash", "-lc", script),
        cwd=str(REMOTE_ROOT),
        env={"PYTHONPATH": str(REMOTE_ROOT)},
        result_path=str(remote),
        deadline_seconds=1_800,
    )
    return run_detached_task(
        _client(info, pod_name, local),
        spec,
        validate=lambda row: row == {"status": "success", "campaign_source_fingerprint": source},
    )


def run_probe(info: dict, pod_name: str, source: str) -> dict:
    local = RUN_ROOT / "infrastructure/retry_probe.json"
    remote = _remote(local)
    spec = RemoteTaskSpec(
        task_id="exp074r-gpu-probe",
        command=(str(REMOTE_PYTHON), "-m", "lab.experiments.exp074.probe", "--output", str(remote)),
        cwd=str(REMOTE_ROOT),
        env={"PYTHONPATH": str(REMOTE_ROOT)},
        result_path=str(remote),
        deadline_seconds=600,
    )
    return run_detached_task(
        _client(info, pod_name, local),
        spec,
        validate=lambda row: (
            row.get("status") == "success"
            and row.get("campaign_source_fingerprint") == source
            and row.get("backend") == "gpu"
            and row.get("preclock_eval_count") == 0
        ),
    )


def run_scientific_task(
    info: dict,
    pod_name: str,
    source: str,
    *,
    topology_seed: int,
    optimizer_seed: int,
    seconds: int,
    arm: str,
) -> dict:
    local = output_path(topology_seed, optimizer_seed, arm)
    remote = _remote(local)
    task_id = f"exp074r-t{topology_seed}-o{optimizer_seed}-{arm}"
    spec = RemoteTaskSpec(
        task_id=task_id,
        command=(
            str(REMOTE_PYTHON),
            "-m",
            "lab.experiments.exp074.runner",
            "--topology-seed",
            str(topology_seed),
            "--optimizer-seed",
            str(optimizer_seed),
            "--seconds",
            str(seconds),
            "--arm",
            arm,
        ),
        cwd=str(REMOTE_ROOT),
        env={"PYTHONPATH": str(REMOTE_ROOT), "JAX_COMPILATION_CACHE_DIR": "/workspace/.jax-cache"},
        result_path=str(remote),
        deadline_seconds=seconds + 900,
    )
    return run_detached_task(
        _client(info, pod_name, local),
        spec,
        validate=lambda row: _validate_task_row(row, source) is not None,
    )

"""Provenance-bound resilient remote setup, probe, and task execution."""

from __future__ import annotations

import json
from pathlib import Path
import time

from lab.campaigns.remote_tasks import (
    RemoteResourceLost,
    RemoteResourceMismatch,
    RemoteTaskSpec,
    ResourceStatus,
    TransportError,
)
from lab.campaigns.resilient_remote_tasks import run_resilient_task
from lab.campaigns.runtime_provenance import validate_runtime_provenance
from lab.campaigns.ssh_remote_tasks import SshRemoteTaskClient
from lab.experiments.exp069.remote import command, rsync_ssh, ssh

from . import protocol
from .gate import _validate_row
from .identity import ROOT
from .pod_contract import (
    PodContractIncomplete,
    PodContractMismatch,
    require_exact_running_pod,
)
from .runner import output_path

KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp075")
REMOTE_PYTHON = REMOTE_VENV / "bin/python"
REMOTE_TASK_ROOT = Path("/workspace/.l2d-exp075-tasks")
REMOTE_CACHE_ROOT = Path("/workspace/.jax-cache/exp075")
RUN_ROOT = ROOT / "run_data/exp075_replicated_parallel8"
SEED_DEADLINE_SECONDS = 3_700
SETUP_DEADLINE_SECONDS = 1_800
PROBE_DEADLINE_SECONDS = 900
SCIENTIFIC_DEADLINE_SECONDS = 900


def _remote(path: Path) -> Path:
    return REMOTE_ROOT / path.relative_to(ROOT)


def _resource_status(bound_info: dict, pod_name: str) -> ResourceStatus:
    pod_id = bound_info["id"]
    try:
        info = json.loads(command(["runpodctl", "pod", "get", pod_id, "--include-machine"], timeout=60))
    except Exception as error:
        try:
            matches = [
                row for row in json.loads(command(["runpodctl", "pod", "list"], timeout=60)) if row.get("id") == pod_id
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
    try:
        require_exact_running_pod(info, pod_id)
    except PodContractMismatch:
        return ResourceStatus.MISMATCH
    except PodContractIncomplete as error:
        raise TransportError(str(error)) from error
    bound_info.update(info)
    return ResourceStatus.RUNNING


def _require_resource(info: dict, pod_name: str) -> None:
    status = _resource_status(info, pod_name)
    if status is ResourceStatus.MISMATCH:
        raise RemoteResourceMismatch("exact EXP-075 resource identity mismatch")
    if status is ResourceStatus.ABSENT:
        raise RemoteResourceLost("exact EXP-075 resource disappeared")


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


def _retry(action, attempts: int = 3):
    for attempt in range(attempts):
        try:
            return action()
        except Exception:
            if attempt + 1 == attempts:
                raise
            time.sleep(5)
    raise AssertionError("unreachable")


def _rsync(info: dict, pod_name: str, source: Path, destination: Path) -> None:
    src = f"{source}/" if source.is_dir() else str(source)
    dst = f"root@{info['ssh']['ip']}:{destination}/" if source.is_dir() else f"root@{info['ssh']['ip']}:{destination}"

    def transfer() -> str:
        _require_resource(info, pod_name)
        return command(
            ["rsync", "-rtz", "--exclude", "__pycache__", "-e", rsync_ssh(info, KEY), src, dst],
            timeout=300,
        )

    _retry(transfer)


def seed_remote_control_plane(info: dict, pod_name: str) -> None:
    _require_resource(info, pod_name)
    install_rsync = (
        "if ! command -v rsync >/dev/null; then DEBIAN_FRONTEND=noninteractive "
        "apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rsync >/dev/null; fi"
    )

    def install() -> str:
        _require_resource(info, pod_name)
        return ssh(info, KEY, install_rsync, timeout=300)

    _retry(install)
    frozen = ROOT / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"

    def make_directories() -> str:
        _require_resource(info, pod_name)
        return ssh(info, KEY, f"mkdir -p {REMOTE_ROOT} {_remote(frozen).parent} {REMOTE_TASK_ROOT} {REMOTE_CACHE_ROOT}")

    _retry(make_directories)
    _rsync(info, pod_name, ROOT / "lab", REMOTE_ROOT / "lab")
    _rsync(info, pod_name, frozen, _remote(frozen))


def run_setup(info: dict, pod_name: str, source: str) -> dict:
    local = RUN_ROOT / "infrastructure/setup.json"
    remote = _remote(local)
    spec = RemoteTaskSpec(
        task_id="exp075-setup",
        command=(
            "python3",
            "-m",
            "lab.experiments.exp075.setup_runner",
            "--output",
            str(remote),
            "--venv",
            str(REMOTE_VENV),
            "--source",
            source,
            "--remote-root",
            str(REMOTE_ROOT),
        ),
        cwd=str(REMOTE_ROOT),
        env={"PYTHONPATH": str(REMOTE_ROOT), "PYTHONHASHSEED": "0"},
        result_path=str(remote),
        deadline_seconds=SETUP_DEADLINE_SECONDS,
    )
    return run_resilient_task(
        _client(info, pod_name, local),
        spec,
        validate=lambda row: (row.get("status") == "success" and row.get("campaign_source_fingerprint") == source),
    )


def run_probe(info: dict, pod_name: str, source: str) -> dict:
    local = RUN_ROOT / "infrastructure/runtime_probe.json"
    remote = _remote(local)
    spec = RemoteTaskSpec(
        task_id="exp075-runtime-probe",
        command=(str(REMOTE_PYTHON), "-m", "lab.experiments.exp075.probe", "--output", str(remote)),
        cwd=str(REMOTE_ROOT),
        env={
            "PYTHONPATH": str(REMOTE_ROOT),
            "PYTHONHASHSEED": "0",
            "JAX_COMPILATION_CACHE_DIR": str(REMOTE_CACHE_ROOT / "probe"),
        },
        result_path=str(remote),
        deadline_seconds=PROBE_DEADLINE_SECONDS,
    )

    def validate(row: dict) -> bool:
        if (
            row.get("status") != "success"
            or row.get("campaign_source_fingerprint") != source
            or row.get("objective_evaluations") != 0
            or len(row.get("task_identities", [])) != 6
        ):
            return False
        validate_runtime_provenance(
            row["runtime_provenance"],
            expected_runtime=row.get("runtime_fingerprint"),
            expected_evaluator=row.get("evaluator_fingerprint"),
        )
        return True

    return run_resilient_task(_client(info, pod_name, local), spec, validate=validate)


def run_scientific_task(
    info: dict,
    pod_name: str,
    source: str,
    runtime_fingerprint: str,
    evaluator_fingerprint: str,
    expected_base: str,
    expected_fork: str,
    *,
    topology_seed: int,
    optimizer_seed: int,
    replicate: int,
    arm: str,
) -> dict:
    local = output_path(topology_seed, optimizer_seed, replicate, arm)
    remote = _remote(local)
    task = protocol.task_id(topology_seed, optimizer_seed, replicate, arm)
    spec = RemoteTaskSpec(
        task_id=task,
        command=(
            str(REMOTE_PYTHON),
            "-m",
            "lab.experiments.exp075.runner",
            "--topology-seed",
            str(topology_seed),
            "--optimizer-seed",
            str(optimizer_seed),
            "--replicate",
            str(replicate),
            "--arm",
            arm,
            "--expected-runtime",
            runtime_fingerprint,
            "--expected-evaluator",
            evaluator_fingerprint,
            "--expected-base",
            expected_base,
            "--expected-fork",
            expected_fork,
        ),
        cwd=str(REMOTE_ROOT),
        env={
            "PYTHONPATH": str(REMOTE_ROOT),
            "PYTHONHASHSEED": "0",
            "JAX_COMPILATION_CACHE_DIR": str(REMOTE_CACHE_ROOT / task),
        },
        result_path=str(remote),
        deadline_seconds=SCIENTIFIC_DEADLINE_SECONDS,
    )
    return run_resilient_task(
        _client(info, pod_name, local),
        spec,
        validate=lambda row: _validate_row(
            row,
            source,
            runtime_fingerprint,
            evaluator_fingerprint,
            expected_base=expected_base,
            expected_fork=expected_fork,
        )
        is not None,
    )

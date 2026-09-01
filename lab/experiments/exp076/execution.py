"""Provenance-bound resilient remote setup, probe, and task execution."""

from __future__ import annotations

from pathlib import Path
import time

from lab.campaigns.remote_shell import command, rsync_ssh, ssh
from lab.campaigns.remote_tasks import (
    RemoteResourceLost,
    RemoteResourceMismatch,
    RemoteTaskSpec,
    ResourceStatus,
    TransportError,
)
from lab.campaigns.resilient_remote_tasks import DurableRemoteWorkerFailed, run_resilient_task
from lab.campaigns.runtime_provenance_v2 import validate_runtime_provenance_v2
from lab.campaigns.ssh_remote_tasks import SshRemoteTaskClient

from . import protocol, provider
from .authority import OFFICIAL_NAADAM, PUBLIC_RECIPE, SUBMISSION48
from .failure_artifacts import bind_failure_artifact
from .identity import ROOT
from .pod_contract import PodContractIncomplete, PodContractMismatch, require_exact_running_pod
from .runner import output_path
from .validation import validate_row

KEY = provider.KEY
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp076")
REMOTE_PYTHON = REMOTE_VENV / "bin/python"
REMOTE_TASK_ROOT = Path("/workspace/.l2d-exp076-tasks")
REMOTE_CACHE_ROOT = Path("/workspace/.jax-cache/exp076")
RUN_ROOT = ROOT / "run_data/exp076_public_naadam"
SEED_DEADLINE_SECONDS = 600
SETUP_DEADLINE_SECONDS = 1_800
PROBE_DEADLINE_SECONDS = 900
SCIENTIFIC_DEADLINE_SECONDS = 600
RECOVERY_SECONDS = 180


def _run_bound_task(client, spec: RemoteTaskSpec, local: Path, validate) -> dict:
    try:
        return run_resilient_task(
            client,
            spec,
            validate=validate,
            recovery_seconds=RECOVERY_SECONDS,
        )
    except DurableRemoteWorkerFailed as error:
        bind_failure_artifact(error, local, spec.task_id, ROOT)
        raise


def _remote(path: Path) -> Path:
    return REMOTE_ROOT / path.relative_to(ROOT)


def _resource_status(info: dict, allowed_centers: frozenset[str]) -> ResourceStatus:
    pod_id = info["id"]
    try:
        current = provider._pod_get(pod_id)
    except Exception as error:
        try:
            listed = provider._exact_from_all(pod_id)
        except Exception as list_error:
            raise TransportError(str(error)) from list_error
        if listed is None:
            return ResourceStatus.ABSENT
        current = listed
    if current.get("id") != pod_id or current.get("name") != provider.POD_NAME:
        return ResourceStatus.MISMATCH
    if str(current.get("runtimeStatus") or "").lower() in provider.TERMINAL_RUNTIME:
        return ResourceStatus.ABSENT
    try:
        require_exact_running_pod(current, pod_id, allowed_centers)
    except PodContractMismatch:
        return ResourceStatus.MISMATCH
    except PodContractIncomplete as error:
        raise TransportError(str(error)) from error
    info.update(current)
    return ResourceStatus.RUNNING


def _require_resource(info: dict, centers: frozenset[str]) -> None:
    status = _resource_status(info, centers)
    if status is ResourceStatus.MISMATCH:
        raise RemoteResourceMismatch("exact EXP-076 resource identity mismatch")
    if status is ResourceStatus.ABSENT:
        raise RemoteResourceLost("exact EXP-076 resource disappeared")


def _client(info: dict, centers: frozenset[str], local: Path) -> SshRemoteTaskClient:
    return SshRemoteTaskClient(
        info=info,
        key=KEY,
        remote_python="python3",
        remote_root=str(REMOTE_ROOT),
        task_root=str(REMOTE_TASK_ROOT),
        local_result=local,
        resource_status=lambda: _resource_status(info, centers),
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


def _rsync(info: dict, centers: frozenset[str], source: Path, destination: Path) -> None:
    src = f"{source}/" if source.is_dir() else str(source)
    dst = f"root@{info['ssh']['ip']}:{destination}/" if source.is_dir() else f"root@{info['ssh']['ip']}:{destination}"

    def transfer() -> str:
        _require_resource(info, centers)
        return command(
            ["rsync", "-rtz", "--exclude", "__pycache__", "-e", rsync_ssh(info, KEY), src, dst],
            timeout=300,
        )

    _retry(transfer)


def seed_remote_control_plane(info: dict, centers: frozenset[str]) -> None:
    _require_resource(info, centers)
    install = (
        "if ! command -v rsync >/dev/null || ! python3 -m venv --help >/dev/null 2>&1; then "
        "DEBIAN_FRONTEND=noninteractive apt-get update -qq && "
        "DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rsync python3-venv >/dev/null; fi"
    )
    _retry(lambda: ssh(info, KEY, install, timeout=300))
    parents = {_remote(path).parent for path in (OFFICIAL_NAADAM, PUBLIC_RECIPE, SUBMISSION48)}
    directories = " ".join(str(path) for path in (REMOTE_ROOT, REMOTE_TASK_ROOT, REMOTE_CACHE_ROOT, *parents))
    _retry(lambda: ssh(info, KEY, f"mkdir -p {directories}", timeout=60))
    _rsync(info, centers, ROOT / "lab", REMOTE_ROOT / "lab")
    for source in (OFFICIAL_NAADAM, PUBLIC_RECIPE, SUBMISSION48):
        _rsync(info, centers, source, _remote(source))


def run_setup(info: dict, centers: frozenset[str], source: str) -> dict:
    local = RUN_ROOT / "infrastructure/setup.json"
    remote = _remote(local)
    spec = RemoteTaskSpec(
        task_id="exp076-setup",
        command=(
            "python3",
            "-m",
            "lab.experiments.exp076.setup_runner",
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
    return _run_bound_task(
        _client(info, centers, local),
        spec,
        local,
        validate=lambda row: row.get("status") == "success" and row.get("campaign_source_fingerprint") == source,
    )


def run_probe(info: dict, centers: frozenset[str], source: str) -> dict:
    local = RUN_ROOT / "infrastructure/runtime_probe.json"
    remote = _remote(local)
    spec = RemoteTaskSpec(
        task_id="exp076-runtime-probe",
        command=(str(REMOTE_PYTHON), "-m", "lab.experiments.exp076.probe", "--output", str(remote)),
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
        if row.get("status") != "success" or row.get("campaign_source_fingerprint") != source:
            return False
        if row.get("objective_evaluations") != 0 or len(row.get("task_identities", [])) != 2:
            return False
        validate_runtime_provenance_v2(
            row["runtime_provenance"],
            expected_runtime=row.get("runtime_fingerprint"),
            expected_evaluator=row.get("evaluator_fingerprint"),
        )
        return True

    return _run_bound_task(_client(info, centers, local), spec, local, validate)


def run_scientific_task(
    info: dict,
    centers: frozenset[str],
    source: str,
    runtime: str,
    evaluator: str,
    identity: dict,
    task: tuple[int, int, int, str, int],
) -> dict:
    local, remote = output_path(*task), _remote(output_path(*task))
    task_id = protocol.task_id(*task)
    topology, optimizer, replicate, arm, population = task
    spec = RemoteTaskSpec(
        task_id=task_id,
        command=(
            str(REMOTE_PYTHON),
            "-m",
            "lab.experiments.exp076.runner",
            "--topology-seed",
            str(topology),
            "--optimizer-seed",
            str(optimizer),
            "--replicate",
            str(replicate),
            "--arm",
            arm,
            "--population-size",
            str(population),
            "--expected-runtime",
            runtime,
            "--expected-evaluator",
            evaluator,
            "--expected-base",
            str(identity["base_hash"]),
            "--expected-fork",
            str(identity["fork_state_fingerprint"]),
        ),
        cwd=str(REMOTE_ROOT),
        env={
            "PYTHONPATH": str(REMOTE_ROOT),
            "PYTHONHASHSEED": "0",
            "JAX_COMPILATION_CACHE_DIR": str(REMOTE_CACHE_ROOT / task_id),
        },
        result_path=str(remote),
        deadline_seconds=SCIENTIFIC_DEADLINE_SECONDS,
    )
    return _run_bound_task(
        _client(info, centers, local),
        spec,
        local,
        validate=lambda row: validate_row(
            row,
            source,
            runtime,
            evaluator,
            expected_base=identity["base_hash"],
            expected_fork=identity["fork_state_fingerprint"],
        )
        is not None,
    )

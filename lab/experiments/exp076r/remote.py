"""Resilient remote setup, probe, and frozen scientific task execution."""

from pathlib import Path

from lab.campaigns.remote_shell import ssh
from lab.campaigns.remote_tasks import RemoteTaskSpec
from lab.campaigns.resilient_remote_tasks import DurableRemoteWorkerFailed, run_resilient_task
from lab.campaigns.runtime_provenance_v2 import validate_runtime_provenance_v2
from lab.campaigns.ssh_remote_tasks import SshRemoteTaskClient
from lab.experiments.exp076 import execution as frozen_execution
from lab.experiments.exp076 import protocol, provider
from lab.experiments.exp076.failure_artifacts import bind_failure_artifact
from lab.experiments.exp076.identity import ROOT
from lab.experiments.exp076.runner import output_path as frozen_output_path
from lab.experiments.exp076.validation import validate_row

from .paths import (
    REMOTE_CACHE_ROOT,
    REMOTE_ROOT,
    REMOTE_TASK_ROOT,
    REMOTE_VENV,
    RUN_ROOT,
    local_output_path,
    remote_path,
)

SEED_DEADLINE_SECONDS = frozen_execution.SEED_DEADLINE_SECONDS
SETUP_DEADLINE_SECONDS = frozen_execution.SETUP_DEADLINE_SECONDS
PROBE_DEADLINE_SECONDS = frozen_execution.PROBE_DEADLINE_SECONDS
SCIENTIFIC_DEADLINE_SECONDS = frozen_execution.SCIENTIFIC_DEADLINE_SECONDS
RECOVERY_SECONDS = frozen_execution.RECOVERY_SECONDS


def _client(info: dict, centers: frozenset[str], local: Path) -> SshRemoteTaskClient:
    return SshRemoteTaskClient(
        info=info,
        key=provider.KEY,
        remote_python="python3",
        remote_root=str(REMOTE_ROOT),
        task_root=str(REMOTE_TASK_ROOT),
        local_result=local,
        resource_status=lambda: frozen_execution._resource_status(info, centers),
    )


def _run(info: dict, centers: frozenset[str], spec: RemoteTaskSpec, local: Path, validate) -> dict:
    try:
        return run_resilient_task(_client(info, centers, local), spec, validate=validate,
                                  recovery_seconds=RECOVERY_SECONDS)
    except DurableRemoteWorkerFailed as error:
        bind_failure_artifact(error, local, spec.task_id, ROOT)
        raise


def prepare_remote(info: dict, centers: frozenset[str]) -> None:
    frozen_execution.seed_remote_control_plane(info, centers)
    directories = " ".join(str(path) for path in (REMOTE_TASK_ROOT, REMOTE_CACHE_ROOT,
                                                   remote_path(RUN_ROOT / "infrastructure")))
    ssh(info, provider.KEY, f"mkdir -p {directories}", timeout=60)


def run_setup(info: dict, centers: frozenset[str], source: str, retry_source: str) -> dict:
    local = RUN_ROOT / "infrastructure/setup.json"
    remote = remote_path(local)
    spec = RemoteTaskSpec(
        task_id="exp076r-setup",
        command=("python3", "-m", "lab.experiments.exp076r.setup_runner",
                 "--output", str(remote), "--venv", str(REMOTE_VENV),
                 "--source", source, "--retry-source", retry_source,
                 "--remote-root", str(REMOTE_ROOT)),
        cwd=str(REMOTE_ROOT),
        env={"PYTHONPATH": str(REMOTE_ROOT), "PYTHONHASHSEED": "0"},
        result_path=str(remote),
        deadline_seconds=SETUP_DEADLINE_SECONDS,
    )
    return _run(info, centers, spec, local,
                lambda row: row.get("status") == "success"
                and row.get("campaign_source_fingerprint") == source
                and row.get("retry_source_fingerprint") == retry_source
                and str(row.get("target_python_version", "")).startswith("Python 3.11."))


def run_probe(info: dict, centers: frozenset[str], source: str) -> dict:
    local = RUN_ROOT / "infrastructure/runtime_probe.json"
    remote = remote_path(local)
    spec = RemoteTaskSpec(
        task_id="exp076r-runtime-probe",
        command=(str(REMOTE_VENV / "bin/python"), "-m", "lab.experiments.exp076.probe",
                 "--output", str(remote)),
        cwd=str(REMOTE_ROOT),
        env={"PYTHONPATH": str(REMOTE_ROOT), "PYTHONHASHSEED": "0",
             "JAX_COMPILATION_CACHE_DIR": str(REMOTE_CACHE_ROOT / "probe")},
        result_path=str(remote),
        deadline_seconds=PROBE_DEADLINE_SECONDS,
    )

    def validate(row: dict) -> bool:
        if row.get("status") != "success" or row.get("campaign_source_fingerprint") != source:
            return False
        if row.get("objective_evaluations") != 0 or len(row.get("task_identities", [])) != 2:
            return False
        validate_runtime_provenance_v2(row["runtime_provenance"],
                                       expected_runtime=row.get("runtime_fingerprint"),
                                       expected_evaluator=row.get("evaluator_fingerprint"))
        return True

    return _run(info, centers, spec, local, validate)


def run_task(info: dict, centers: frozenset[str], source: str, runtime: str, evaluator: str,
             identity: dict, task: tuple[int, int, int, str, int]) -> dict:
    local, remote = local_output_path(*task), frozen_execution._remote(frozen_output_path(*task))
    topology, optimizer, replicate, arm, population = task
    task_id = protocol.task_id(*task)
    spec = RemoteTaskSpec(
        task_id=task_id,
        command=(str(REMOTE_VENV / "bin/python"), "-m", "lab.experiments.exp076.runner",
                 "--topology-seed", str(topology), "--optimizer-seed", str(optimizer),
                 "--replicate", str(replicate), "--arm", arm, "--population-size", str(population),
                 "--expected-runtime", runtime, "--expected-evaluator", evaluator,
                 "--expected-base", str(identity["base_hash"]),
                 "--expected-fork", str(identity["fork_state_fingerprint"])),
        cwd=str(REMOTE_ROOT),
        env={"PYTHONPATH": str(REMOTE_ROOT), "PYTHONHASHSEED": "0",
             "JAX_COMPILATION_CACHE_DIR": str(REMOTE_CACHE_ROOT / task_id)},
        result_path=str(remote),
        deadline_seconds=SCIENTIFIC_DEADLINE_SECONDS,
    )
    return _run(info, centers, spec, local,
                lambda row: validate_row(row, source, runtime, evaluator,
                                         expected_base=identity["base_hash"],
                                         expected_fork=identity["fork_state_fingerprint"]) is not None)

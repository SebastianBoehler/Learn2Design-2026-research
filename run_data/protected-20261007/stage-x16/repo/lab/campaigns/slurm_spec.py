"""Immutable ML Cloud Slurm job identity and terminal records."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}")
_SHA256 = re.compile(r"[0-9a-f]{64}")
_MEMORY = re.compile(r"[1-9][0-9]*(?:[KMGTP])")
_TIME = re.compile(r"(?:[0-9]+-)?[0-9]{2}:[0-9]{2}:[0-9]{2}")
_CONTROLLER_ARTIFACT_NAMES = frozenset(
    {
        ".controller.lock",
        "attempt.json",
        "submission.json",
        "identity.json",
        "rollback.json",
        "rollback-confirmed.json",
        "terminal.json",
        "failure.json",
        "outcome.json",
    }
)


def _identifier(name: str, value: str) -> None:
    if _IDENTIFIER.fullmatch(value) is None:
        raise ValueError(f"{name} must be a safe non-empty identifier")


def _scheduler_path(name: str, path: Path) -> None:
    raw = str(path)
    if not path.is_absolute():
        raise ValueError(f"{name} must be absolute")
    if path == Path(path.anchor):
        raise ValueError(f"{name} must not be a filesystem root")
    if ".." in path.parts:
        raise ValueError(f"{name} must not contain parent traversal")
    if any(character.isspace() or not character.isprintable() for character in raw):
        raise ValueError(f"{name} must not contain whitespace or control characters")


@dataclass(frozen=True)
class SlurmJobSpec:
    task_id: str
    experiment: str
    submission_nonce: str
    cluster: str
    user: str
    account: str
    partition: str
    qos: str
    job_name: str
    campaign_dir: Path
    stdout_path: Path
    stderr_path: Path
    result_path: Path
    source_sha256: str
    script_sha256: str
    nodes: int
    tasks: int
    gpus: int
    cpus: int
    memory: str
    time_limit: str
    controller_timeout_seconds: int

    @property
    def total_cpus(self) -> int:
        return self.tasks * self.cpus

    def as_dict(self) -> dict[str, object]:
        return {
            "task_id": self.task_id,
            "experiment": self.experiment,
            "submission_nonce": self.submission_nonce,
            "cluster": self.cluster,
            "user": self.user,
            "account": self.account,
            "partition": self.partition,
            "qos": self.qos,
            "job_name": self.job_name,
            "campaign_dir": str(self.campaign_dir),
            "stdout_path": str(self.stdout_path),
            "stderr_path": str(self.stderr_path),
            "result_path": str(self.result_path),
            "source_sha256": self.source_sha256,
            "script_sha256": self.script_sha256,
            "nodes": self.nodes,
            "tasks": self.tasks,
            "gpus": self.gpus,
            "cpus": self.cpus,
            "memory": self.memory,
            "time_limit": self.time_limit,
            "controller_timeout_seconds": self.controller_timeout_seconds,
        }

    @classmethod
    def from_dict(cls, value: dict[str, object]) -> "SlurmJobSpec":
        spec = cls(
            task_id=str(value["task_id"]),
            experiment=str(value["experiment"]),
            submission_nonce=str(value["submission_nonce"]),
            cluster=str(value["cluster"]),
            user=str(value["user"]),
            account=str(value["account"]),
            partition=str(value["partition"]),
            qos=str(value["qos"]),
            job_name=str(value["job_name"]),
            campaign_dir=Path(str(value["campaign_dir"])),
            stdout_path=Path(str(value["stdout_path"])),
            stderr_path=Path(str(value["stderr_path"])),
            result_path=Path(str(value["result_path"])),
            source_sha256=str(value["source_sha256"]),
            script_sha256=str(value["script_sha256"]),
            nodes=int(value["nodes"]),
            tasks=int(value["tasks"]),
            gpus=int(value["gpus"]),
            cpus=int(value["cpus"]),
            memory=str(value["memory"]),
            time_limit=str(value["time_limit"]),
            controller_timeout_seconds=int(value["controller_timeout_seconds"]),
        )
        spec.validate()
        return spec

    def validate(self) -> None:
        for name in (
            "task_id",
            "experiment",
            "submission_nonce",
            "cluster",
            "user",
            "account",
            "partition",
            "qos",
            "job_name",
        ):
            _identifier(name, str(getattr(self, name)))
        if self.job_name != self.submission_nonce:
            raise ValueError("job_name must equal submission_nonce for accounting reconciliation")
        if _SHA256.fullmatch(self.source_sha256) is None or _SHA256.fullmatch(self.script_sha256) is None:
            raise ValueError("source_sha256 and script_sha256 must be lowercase SHA-256")
        if any(value <= 0 for value in (self.nodes, self.tasks, self.cpus)) or self.gpus < 0:
            raise ValueError("nodes, tasks, and cpus must be positive; gpus must be nonnegative")
        if _MEMORY.fullmatch(self.memory) is None or _TIME.fullmatch(self.time_limit) is None:
            raise ValueError("memory or time_limit is not a supported Slurm value")
        days, clock = self.time_limit.split("-", 1) if "-" in self.time_limit else ("0", self.time_limit)
        hours, minutes, seconds = (int(part) for part in clock.split(":"))
        if minutes >= 60 or seconds >= 60:
            raise ValueError("time_limit minutes and seconds must be below 60")
        slurm_seconds = int(days) * 86_400 + hours * 3_600 + minutes * 60 + seconds
        if self.controller_timeout_seconds < slurm_seconds + 60:
            raise ValueError("controller_timeout_seconds must exceed Slurm time_limit by at least 60 seconds")
        _scheduler_path("campaign_dir", self.campaign_dir)
        root = self.campaign_dir
        for name in ("stdout_path", "stderr_path", "result_path"):
            path = getattr(self, name)
            _scheduler_path(name, path)
            if not path.is_relative_to(root):
                raise ValueError(f"{name} must be absolute and below campaign_dir")
            if name in {"stdout_path", "stderr_path"} and str(path).count("%j") != 1:
                raise ValueError(f"{name} must contain exactly one %j job placeholder")
        job_paths = (self.stdout_path, self.stderr_path, self.result_path)
        if len(set(job_paths)) != len(job_paths):
            raise ValueError("stdout_path, stderr_path, and result_path must be distinct")
        reserved_paths = {root / name for name in _CONTROLLER_ARTIFACT_NAMES}
        if any(path in reserved_paths for path in job_paths):
            raise ValueError("job output path collides with a reserved controller artifact")

    def identity(self, job_id: str) -> dict[str, object]:
        return {
            "schema": "learn2design.slurm-identity.v1",
            "task_id": self.task_id,
            "experiment": self.experiment,
            "submission_nonce": self.submission_nonce,
            "job_id": job_id,
            "job_name": self.job_name,
            "cluster": self.cluster,
            "user": self.user,
            "account": self.account,
            "partition": self.partition,
            "qos": self.qos,
            "source_sha256": self.source_sha256,
            "script_sha256": self.script_sha256,
            "nodes": self.nodes,
            "tasks": self.tasks,
            "gpus": self.gpus,
            "cpus": self.cpus,
            "memory": self.memory,
            "time_limit": self.time_limit,
            "stdout_path": str(self.stdout_path),
            "stderr_path": str(self.stderr_path),
            "result_path": str(self.result_path),
        }


@dataclass(frozen=True)
class SlurmJob:
    job_id: str
    job_name: str
    cluster: str
    user: str
    account: str
    partition: str
    qos: str
    comment: str
    state: str
    held: bool
    nodes: int
    tasks: int
    cpus: int
    gpus: int
    memory: str
    time_limit: str
    stdout_path: str
    stderr_path: str
    work_dir: str


@dataclass(frozen=True)
class SlurmTerminal:
    job_id: str
    state: str
    exit_code: str
    elapsed: str


@dataclass(frozen=True)
class SlurmAccounting:
    job_id: str
    cluster: str
    user: str
    account: str
    partition: str
    qos: str
    job_name: str
    state: str
    exit_code: str
    elapsed: str

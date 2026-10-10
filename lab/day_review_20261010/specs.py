"""Freeze future-only science and zero-GPU supervisor specifications."""
from __future__ import annotations

import hashlib
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber
from lab.campaigns.slurm_control_store import ensure_private_directory
from lab.campaigns.slurm_spec import SlurmJobSpec

SCIENCE_BUDGET = 14400
RELEASE_DEADLINE_UTC = "2026-10-10T14:15:00+00:00"
AUTHORITY = dict(cluster="galvani", user="gfh527", account="gehler", qos="normal")


def _build(*, task_id, nonce, campaign_dir, source_sha256, command, repo,
           partition, gpus, cpus, memory, wall, timeout):
    directory, repo = Path(campaign_dir), Path(repo)
    spec = SlurmJobSpec(task_id=task_id, experiment="DAY-REVIEW-20261010",
        submission_nonce=nonce, job_name=nonce, campaign_dir=directory,
        stdout_path=directory / "logs/%j.out", stderr_path=directory / "logs/%j.err",
        result_path=directory / "result.json", source_sha256=source_sha256,
        script_sha256="0" * 64, nodes=1, tasks=1, partition=partition, gpus=gpus,
        cpus=cpus, memory=memory, time_limit=wall, controller_timeout_seconds=timeout,
        **AUTHORITY)
    spec.validate()
    if not repo.is_absolute():
        raise ValueError("repo must be absolute")
    directives = [f"#SBATCH --{key}={value}" for key, value in (
        ("job-name", nonce), ("comment", nonce), ("account", spec.account), ("partition", partition),
        ("qos", spec.qos), ("nodes", 1), ("ntasks", 1), ("cpus-per-task", cpus),
        ("mem", memory), ("time", wall), ("chdir", directory),
        ("output", spec.stdout_path), ("error", spec.stderr_path))]
    if gpus:
        directives.extend(("#SBATCH --gres=gpu:1", "#SBATCH --exclude=galvani-cn213"))
    script = ("#!/bin/bash\n" + "\n".join(directives) + "\nset -euo pipefail\numask 077\n"
              + f"export PYTHONPATH={shlex.quote(str(repo))}\n"
              + ("export JAX_PLATFORMS=cuda\n" if gpus else "")
              + "exec " + shlex.join([str(x) for x in command]) + "\n").encode()
    spec = SlurmJobSpec.from_dict({**spec.as_dict(), "script_sha256": hashlib.sha256(script).hexdigest()})
    return spec, script


def science_spec(*, task_id, nonce, campaign_dir, source_sha256, python, repo,
                 worker_manifest_path, worker_manifest_sha256):
    command = [python, "-m", "lab.day_review_20261010.entry", "--manifest",
               worker_manifest_path, "--manifest-sha256", worker_manifest_sha256]
    return _build(task_id=task_id, nonce=nonce, campaign_dir=campaign_dir,
        source_sha256=source_sha256, command=command, repo=repo,
        partition="a100-galvani", gpus=1, cpus=2, memory="32G",
        wall="04:30:00", timeout=172800)


def qualification_spec(*, task_id, nonce, campaign_dir, source_sha256, python, repo,
                       worker_manifest_path, worker_manifest_sha256):
    command = [python, "-m", "lab.day_review_20261010.entry", "--manifest",
               worker_manifest_path, "--manifest-sha256", worker_manifest_sha256]
    return _build(task_id=task_id, nonce=nonce, campaign_dir=campaign_dir,
        source_sha256=source_sha256, command=command, repo=repo,
        partition="a100-galvani", gpus=1, cpus=2, memory="32G",
        wall="00:45:00", timeout=7200)


def infra_spec(*, task_id, nonce, campaign_dir, source_sha256, python, repo,
               manifest_path, manifest_sha256):
    command = [python, "-m", "lab.day_review_20261010.infra", "--manifest",
               manifest_path, "--manifest-sha256", manifest_sha256]
    return _build(task_id=task_id, nonce=nonce, campaign_dir=campaign_dir,
        source_sha256=source_sha256, command=command, repo=repo,
        partition="a100-galvani", gpus=1, cpus=2, memory="32G",
        wall="00:10:00", timeout=7200)


def manager_spec(*, task_id, nonce, campaign_dir, source_sha256, python, repo,
                 manager_partition, manifest_path, manifest_sha256):
    if manager_partition not in {"cpu-galvani", "v100-galvani"}:
        raise ValueError("manager_partition must be the exact qualified CPU allocation partition")
    command = [python, "-m", "lab.day_review_20261010.manager", "--manifest",
               manifest_path, "--manifest-sha256", manifest_sha256]
    return _build(task_id=task_id, nonce=nonce, campaign_dir=campaign_dir,
        source_sha256=source_sha256, command=command, repo=repo,
        partition=manager_partition, gpus=0, cpus=1, memory="2G",
        wall="2-00:00:00", timeout=176400)


def freeze_job(spec, script):
    """Persist exact buffered batch bytes and their specification once."""
    spec.validate()
    if hashlib.sha256(script).hexdigest() != spec.script_sha256:
        raise ValueError("batch script fingerprint mismatch")
    control = spec.campaign_dir / "control"
    for directory in (spec.campaign_dir, spec.stdout_path.parent, control):
        ensure_private_directory(directory)
    write_bytes_durable_no_clobber(control / "job.sbatch", script)
    write_json_durable_no_clobber(control / "spec.json", spec.as_dict())
    return control / "spec.json", control / "job.sbatch"

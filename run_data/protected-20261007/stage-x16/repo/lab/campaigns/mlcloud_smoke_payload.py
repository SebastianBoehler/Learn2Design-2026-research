"""Zero-Objective compute-node payload for an ML Cloud lifecycle smoke test."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
from io import StringIO
import json
import os
from pathlib import Path
import platform
import shlex
import socket
import subprocess
from collections.abc import Callable, Mapping

from .durable_artifacts import write_json_durable_no_clobber
from .slurm_spec import SlurmJobSpec


Command = Callable[[list[str]], str]


def _command(argv: list[str]) -> str:
    completed = subprocess.run(argv, check=True, capture_output=True, text=True, timeout=30)
    return completed.stdout.strip()


def render_smoke_batch(
    spec: SlurmJobSpec,
    *,
    remote_python: str,
    remote_root: Path,
) -> bytes:
    if not remote_root.is_absolute() or not Path(remote_python).is_absolute():
        raise ValueError("smoke batch paths must be absolute")
    spec.validate()
    command = shlex.join(
        [
            remote_python,
            "-m",
            "lab.campaigns.mlcloud_smoke_payload",
            "--result",
            str(spec.result_path),
            "--task-id",
            spec.task_id,
            "--experiment",
            spec.experiment,
        ]
    )
    return (
        "#!/usr/bin/env bash\n"
        f"#SBATCH --job-name={spec.job_name}\n"
        f"#SBATCH --account={spec.account}\n"
        f"#SBATCH --partition={spec.partition}\n"
        f"#SBATCH --qos={spec.qos}\n"
        f"#SBATCH --comment={spec.submission_nonce}\n"
        f"#SBATCH --nodes={spec.nodes}\n"
        f"#SBATCH --ntasks={spec.tasks}\n"
        + (f"#SBATCH --gpus={spec.gpus}\n" if spec.gpus else "")
        +
        f"#SBATCH --cpus-per-task={spec.cpus}\n"
        f"#SBATCH --mem={spec.memory}\n"
        f"#SBATCH --time={spec.time_limit}\n"
        f"#SBATCH --output={spec.stdout_path}\n"
        f"#SBATCH --error={spec.stderr_path}\n"
        f"#SBATCH --chdir={spec.campaign_dir}\n"
        "set -euo pipefail\n"
        "umask 077\n"
        f"export PYTHONPATH={shlex.quote(str(remote_root))}\n"
        f"exec {command}\n"
    ).encode()


def run_smoke(
    result_path: Path,
    *,
    task_id: str,
    experiment: str,
    environment: Mapping[str, str] = os.environ,
    command: Command = _command,
) -> dict[str, object]:
    required = ("SLURM_JOB_ID", "SLURM_JOB_NUM_NODES", "SLURM_NTASKS", "CUDA_VISIBLE_DEVICES")
    missing = [name for name in required if not environment.get(name)]
    if missing:
        raise RuntimeError(f"missing Slurm environment: {','.join(missing)}")
    visible = environment["CUDA_VISIBLE_DEVICES"].split(",")
    if len(visible) != 1:
        raise RuntimeError("smoke job must expose exactly one CUDA device")
    output = command(
        [
            "nvidia-smi",
            "--query-gpu=name,uuid,memory.total,driver_version",
            "--format=csv,noheader,nounits",
        ]
    )
    rows = list(csv.reader(StringIO(output)))
    if len(rows) != 1 or len(rows[0]) != 4:
        raise RuntimeError("nvidia-smi must report exactly one allocated GPU")
    name, uuid, memory, driver = (field.strip() for field in rows[0])
    row: dict[str, object] = {
        "schema": "learn2design.mlcloud-smoke.v1",
        "status": "success",
        "task_id": task_id,
        "experiment": experiment,
        "job_id": environment["SLURM_JOB_ID"],
        "slurm": {
            "nodes": environment["SLURM_JOB_NUM_NODES"],
            "tasks": environment["SLURM_NTASKS"],
            "cpus_per_node": environment.get("SLURM_JOB_CPUS_PER_NODE"),
        },
        "cuda_visible_devices": visible,
        "gpu": {
            "name": name,
            "uuid": uuid,
            "memory_mib": int(memory),
            "driver_version": driver,
        },
        "host": socket.gethostname(),
        "python": platform.python_version(),
        "recorded_at": datetime.now(timezone.utc).isoformat(),
    }
    write_json_durable_no_clobber(result_path, row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--result", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--experiment", required=True)
    args = parser.parse_args()
    print(
        json.dumps(
            run_smoke(args.result, task_id=args.task_id, experiment=args.experiment),
            sort_keys=True,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()

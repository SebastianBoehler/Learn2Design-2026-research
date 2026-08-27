"""Exact-ID SSH, synchronization, and watchdog operations for EXP-069."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def command(argv: list[str], *, timeout: int | None = None) -> str:
    try:
        result = subprocess.run(argv, check=True, capture_output=True, text=True, timeout=timeout)
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or str(error)).strip()
        raise RuntimeError(f"command failed with exit {error.returncode}: {detail}") from error
    return result.stdout.strip()


def pod_get(pod_id: str) -> dict:
    return json.loads(command(["runpodctl", "pod", "get", pod_id, "--include-machine"]))


def ssh(info: dict, key: Path, remote_command: str, *, timeout: int = 60) -> str:
    return command(
        [
            "ssh",
            "-n",
            "-i",
            str(key),
            "-p",
            str(info["ssh"]["port"]),
            "-o",
            "BatchMode=yes",
            "-o",
            "ConnectTimeout=20",
            "-o",
            "StrictHostKeyChecking=accept-new",
            f"root@{info['ssh']['ip']}",
            remote_command,
        ],
        timeout=timeout,
    )


def rsync_ssh(info: dict, key: Path) -> str:
    return (
        f"ssh -i {key} -p {info['ssh']['port']} -o BatchMode=yes "
        "-o ConnectTimeout=20 -o StrictHostKeyChecking=accept-new"
    )


def launch_stop_watchdog(pod_id: str, delay_seconds: int, log_path: Path) -> None:
    if re.fullmatch(r"[a-z0-9]+", pod_id) is None or delay_seconds < 1:
        raise ValueError("watchdog requires an exact pod ID and positive delay")
    log_path.parent.mkdir(parents=True, exist_ok=True)
    script = 'sleep "$1"; runpodctl pod stop "$2" >>"$3" 2>&1'
    subprocess.Popen(
        ["sh", "-c", script, "exp069-watchdog", str(delay_seconds), pod_id, str(log_path)],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )


def _tree_manifest(directory: Path) -> str:
    return "\n".join(
        f"{hashlib.sha256(path.read_bytes()).hexdigest()}  ./{path.relative_to(directory).as_posix()}"
        for path in sorted(directory.rglob("*"))
        if path.is_file()
    )


def sync_tree(info: dict, key: Path, remote: Path, local: Path) -> None:
    local.parent.mkdir(parents=True, exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix=f".{local.name}.sync-", dir=local.parent))
    try:
        command(
            [
                "rsync",
                "-rtz",
                "-e",
                rsync_ssh(info, key),
                f"root@{info['ssh']['ip']}:{remote}/",
                f"{temporary}/",
            ],
            timeout=300,
        )
        remote_manifest = ssh(
            info,
            key,
            f"cd {remote}; find . -type f -print0 | sort -z | xargs -0 -r sha256sum",
        )
        if _tree_manifest(temporary).strip() != remote_manifest.strip():
            raise RuntimeError(f"remote/local tree hash mismatch: {remote}")
        if local.exists():
            for path in sorted(local.rglob("*")):
                if path.is_file():
                    candidate = temporary / path.relative_to(local)
                    if not candidate.is_file() or path.read_bytes() != candidate.read_bytes():
                        raise RuntimeError(f"existing local result differs from remote: {path}")
        for path in sorted(temporary.rglob("*")):
            if path.is_file():
                destination = local / path.relative_to(temporary)
                if not destination.exists():
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    os.replace(path, destination)
    finally:
        shutil.rmtree(temporary, ignore_errors=True)

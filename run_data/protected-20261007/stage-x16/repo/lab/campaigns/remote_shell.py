"""Bounded non-interactive shell helpers for future remote campaigns."""

from __future__ import annotations

from pathlib import Path
import shlex
import subprocess


def command(argv: list[str], timeout: float) -> str:
    completed = subprocess.run(
        argv,
        check=True,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    return completed.stdout.strip()


def ssh_options(info: dict, key: Path) -> list[str]:
    return [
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
        "ServerAliveInterval=15",
        "-o",
        "ServerAliveCountMax=3",
        "-o",
        "TCPKeepAlive=yes",
        "-o",
        "StrictHostKeyChecking=accept-new",
    ]


def ssh(info: dict, key: Path, remote_command: str, timeout: float = 60) -> str:
    return command(
        ["ssh", *ssh_options(info, key), f"root@{info['ssh']['ip']}", remote_command],
        timeout,
    )


def rsync_ssh(info: dict, key: Path) -> str:
    options = [part for part in ssh_options(info, key) if part != "-n"]
    return " ".join(shlex.quote(part) for part in ["ssh", *options])

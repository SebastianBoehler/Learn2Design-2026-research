"""Remote-side detached task supervisor with durable idempotent state."""

from __future__ import annotations

import argparse
import base64
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
from typing import IO

from .remote_tasks import RemoteState, RemoteTaskSpec, validate_task_id

SENTINEL = "REMOTE_TASK_JSON="


def _task_dir(task_root: Path, task_id: str) -> Path:
    return task_root / validate_task_id(task_id)


def _paths(task_root: Path, task_id: str) -> dict[str, Path]:
    directory = _task_dir(task_root, task_id)
    return {
        "directory": directory,
        "request": directory / "request.json",
        "state": directory / "state.json",
        "lock": directory / "task.lock",
        "log": directory / "task.log",
    }


def _write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)
    descriptor = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


def _read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _state_from_dict(value: dict) -> RemoteState:
    return RemoteState(
        task_id=value["task_id"],
        status=value["status"],
        pid=value.get("pid"),
        exit_code=value.get("exit_code"),
        error=value.get("error"),
    )


def _state_dict(state: RemoteState) -> dict:
    return {
        "task_id": state.task_id,
        "status": state.status,
        "pid": state.pid,
        "exit_code": state.exit_code,
        "error": state.error,
    }


def _locked(paths: dict[str, Path]) -> IO[str]:
    paths["directory"].mkdir(parents=True, exist_ok=True)
    stream = paths["lock"].open("a+", encoding="utf-8")
    fcntl.flock(stream.fileno(), fcntl.LOCK_EX)
    return stream


def inspect_task(task_root: Path, task_id: str) -> RemoteState:
    return _state_from_dict(_read_json(_paths(task_root, task_id)["state"]))


def submit_task(task_root: Path, spec: RemoteTaskSpec) -> RemoteState:
    """Start one detached supervisor or return the same task's durable state."""
    paths = _paths(task_root, spec.task_id)
    with _locked(paths):
        if paths["request"].is_file():
            if _read_json(paths["request"]) != spec.as_dict():
                raise ValueError("task_id already belongs to a different specification")
            return inspect_task(task_root, spec.task_id)
        _write_json(paths["request"], spec.as_dict())
        starting = RemoteState(spec.task_id, "starting")
        _write_json(paths["state"], _state_dict(starting))
        try:
            process = subprocess.Popen(
                [
                    sys.executable,
                    "-m",
                    "lab.campaigns.remote_worker",
                    "execute",
                    "--task-root",
                    str(task_root),
                    "--task-id",
                    spec.task_id,
                ],
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
                close_fds=True,
            )
        except BaseException as error:
            failed = RemoteState(spec.task_id, "failed", error=f"{type(error).__name__}: {error}")
            _write_json(paths["state"], _state_dict(failed))
            raise
        starting = RemoteState(spec.task_id, "starting", pid=process.pid)
        _write_json(paths["state"], _state_dict(starting))
        return starting


def execute_task(task_root: Path, task_id: str) -> RemoteState:
    paths = _paths(task_root, task_id)
    with _locked(paths):
        spec = RemoteTaskSpec.from_dict(_read_json(paths["request"]))
        current = inspect_task(task_root, task_id)
        if current.status in {"success", "failed"}:
            return current
        running = RemoteState(task_id, "running", pid=os.getpid())
        _write_json(paths["state"], _state_dict(running))
    try:
        paths["log"].parent.mkdir(parents=True, exist_ok=True)
        with paths["log"].open("ab") as log:
            completed = subprocess.run(
                spec.command,
                cwd=spec.cwd,
                env=os.environ | dict(spec.env),
                stdin=subprocess.DEVNULL,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
                timeout=spec.deadline_seconds,
            )
        result_exists = Path(spec.result_path).is_file()
        if completed.returncode == 0 and result_exists:
            terminal = RemoteState(task_id, "success", pid=os.getpid(), exit_code=0)
        else:
            detail = f"exit={completed.returncode} result_exists={result_exists}"
            terminal = RemoteState(task_id, "failed", pid=os.getpid(), exit_code=completed.returncode, error=detail)
    except BaseException as error:
        terminal = RemoteState(task_id, "failed", pid=os.getpid(), error=f"{type(error).__name__}: {error}")
    with _locked(paths):
        _write_json(paths["state"], _state_dict(terminal))
    return terminal


def _decode_spec(encoded: str) -> RemoteTaskSpec:
    value = json.loads(base64.urlsafe_b64decode(encoded.encode()).decode())
    return RemoteTaskSpec.from_dict(value)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("submit", "inspect", "execute"))
    parser.add_argument("--task-root", type=Path, required=True)
    parser.add_argument("--task-id")
    parser.add_argument("--encoded-spec")
    args = parser.parse_args()
    if args.action == "submit":
        if not args.encoded_spec:
            parser.error("submit requires --encoded-spec")
        state = submit_task(args.task_root, _decode_spec(args.encoded_spec))
    elif args.action == "inspect":
        if not args.task_id:
            parser.error("inspect requires --task-id")
        state = inspect_task(args.task_root, args.task_id)
    else:
        if not args.task_id:
            parser.error("execute requires --task-id")
        state = execute_task(args.task_root, args.task_id)
    print(SENTINEL + json.dumps(_state_dict(state), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()

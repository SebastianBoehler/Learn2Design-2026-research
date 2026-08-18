"""Provision, execute, sync, and stop the two exact EXP-055R RunPods."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import shlex
import subprocess
import time

from .identity import HERE, ROOT, require_expected_fingerprint
from .protocol import ARCHIVE_RESET, CONTINUE, OPTIMIZER_SEED, TOPOLOGY_SEEDS


EXPECTED_IMAGE = "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404"
EXPECTED_VOLUME = "z4dv28i980"
EXPECTED_GPU = "NVIDIA A100-SXM4-80GB"
EXPECTED_RATE = 1.59
POD_NAMES = {
    "main": "learn2design-exp055r-main",
    "extension": "learn2design-exp055r-extension",
}
DATA_CENTER = "US-MD-1"
MAIN_POD_SECONDS = 2 * 60 * 60
EXTENSION_POD_SECONDS = 60 * 60
KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_RESULTS = REMOTE_ROOT / ".weco/overnight_a100/exp055_selector_fork/results"
LOCAL_RESULTS = ROOT / ".weco/overnight_a100/exp055_selector_fork/results"
REMOTE_CAMPAIGN = REMOTE_RESULTS.parent
LOCAL_CAMPAIGN = LOCAL_RESULTS.parent
FAILED_ATTEMPT = "attempt-001-json-infinity"
def command(argv: list[str], *, timeout: int | None = None) -> str:
    try:
        result = subprocess.run(
            argv, check=True, text=True, capture_output=True, timeout=timeout
        )
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or str(error)).strip()
        raise RuntimeError(
            f"command failed with exit {error.returncode}: {detail}"
        ) from error
    return result.stdout.strip()
def user_state() -> tuple[float, float]:
    row = json.loads(command(["runpodctl", "user"]))
    return float(row["clientBalance"]), float(row.get("currentSpendPerHr") or 0.0)


def pod_get(pod_id: str) -> dict:
    return json.loads(command(["runpodctl", "pod", "get", pod_id]))
def ssh_argv(info: dict, remote_command: str) -> list[str]:
    return [
        "ssh", "-n", "-i", str(KEY), "-p", str(info["ssh"]["port"]),
        "-o", "BatchMode=yes", "-o", "ConnectTimeout=20",
        "-o", "StrictHostKeyChecking=accept-new",
        f"root@{info['ssh']['ip']}", remote_command,
    ]


def ssh(info: dict, remote_command: str, *, timeout: int = 60) -> str:
    return command(ssh_argv(info, remote_command), timeout=timeout)
def rsync_ssh(info: dict) -> str:
    return (
        f"ssh -i {KEY} -p {info['ssh']['port']} -o BatchMode=yes "
        "-o ConnectTimeout=20 -o StrictHostKeyChecking=accept-new"
    )
def require_launch_budget() -> None:
    balance, existing_spend = user_state()
    campaign_cost = EXPECTED_RATE * (MAIN_POD_SECONDS + EXTENSION_POD_SECONDS) / 3600
    projected = balance - campaign_cost - existing_spend * MAIN_POD_SECONDS / 3600
    if projected <= 0:
        raise RuntimeError(f"insufficient balance for hard cap: projected={projected:.6f}")
    print(
        f"EXP055_BUDGET balance={balance:.6f} existing_rate={existing_spend:.6f} "
        f"projected_after_cap={projected:.6f} reserve_floor_override=user-approved",
        flush=True,
    )
def work_plan(pod_ids: tuple[str, str]) -> dict[str, tuple[tuple[int, ...], int]]:
    if len(set(pod_ids)) != 2:
        raise ValueError("EXP-055R requires two distinct exact pod IDs")
    return {
        pod_ids[0]: ((156, 157, 158, 159), MAIN_POD_SECONDS),
        pod_ids[1]: ((160, 161), EXTENSION_POD_SECONDS),
    }
def require_exact_pod(info: dict, pod_id: str, name: str) -> None:
    expected = {
        "id": pod_id, "name": name, "runtimeStatus": "running", "gpuCount": 1,
        "imageName": EXPECTED_IMAGE, "volumeMountPath": "/workspace",
    }
    for field, value in expected.items():
        if info.get(field) != value:
            raise RuntimeError(
                f"pod {field} mismatch: expected={value!r} actual={info.get(field)!r}"
            )
    gpu = info.get("gpuDisplayName") or info.get("machine", {}).get("gpuDisplayName")
    if gpu != EXPECTED_GPU:
        raise RuntimeError(f"pod GPU mismatch: expected={EXPECTED_GPU!r} actual={gpu!r}")
    if float(info.get("costPerHr", -1)) != EXPECTED_RATE:
        raise RuntimeError(f"pod rate mismatch: {info.get('costPerHr')}")


def create_pod(role: str, max_seconds: int) -> dict:
    name = POD_NAMES[role]
    stop_after = (
        datetime.now(timezone.utc) + timedelta(seconds=max_seconds)
    ).isoformat(timespec="seconds").replace("+00:00", "Z")
    created = json.loads(command([
        "runpodctl", "pod", "create", "--name", name, "--cloud-type", "SECURE",
        "--gpu-id", EXPECTED_GPU, "--gpu-count", "1", "--image", EXPECTED_IMAGE,
        "--network-volume-id", EXPECTED_VOLUME, "--volume-mount-path", "/workspace",
        "--data-center-ids", DATA_CENTER, "--ports", "22/tcp", "--stop-after", stop_after,
    ]))
    pod_id = created["id"]
    try:
        deadline = time.monotonic() + 600
        while time.monotonic() < deadline:
            info = pod_get(pod_id)
            if info.get("runtimeStatus") == "running" and info.get("ssh", {}).get("ip"):
                try:
                    info["gpuDisplayName"] = ssh(
                        info, "nvidia-smi --query-gpu=name --format=csv,noheader | head -n1",
                        timeout=30,
                    )
                    require_exact_pod(info, pod_id, name)
                    print(f"EXP055R_PROVISIONED role={role} pod={pod_id}", flush=True)
                    return info
                except RuntimeError:
                    pass
            time.sleep(5)
        raise TimeoutError(f"pod {pod_id} did not become exact and SSH-ready")
    except Exception:
        stop_pod(pod_id)
        raise


def stop_pod(pod_id: str) -> None:
    subprocess.run(["runpodctl", "pod", "stop", pod_id], text=True, capture_output=True)
    for _ in range(24):
        try:
            if pod_get(pod_id).get("runtimeStatus") != "running":
                print(f"EXP055_STOPPED pod={pod_id}", flush=True)
                return
        except (subprocess.SubprocessError, RuntimeError):
            return
        time.sleep(5)
    raise RuntimeError(f"exact pod {pod_id} did not stop")


def sync_source(info: dict) -> None:
    ssh(info, f"mkdir -p {REMOTE_ROOT / 'lab'} {REMOTE_RESULTS.parent}")
    command([
        "rsync", "-rtz", "--exclude", "__pycache__", "--exclude", "tests",
        "-e", rsync_ssh(info), f"{ROOT / 'lab'}/",
        f"root@{info['ssh']['ip']}:{REMOTE_ROOT / 'lab'}/",
    ], timeout=120)


def prepare(info: dict, *, archive_existing: bool) -> None:
    archive = ""
    if archive_existing:
        archive = (
            f"if test -e {REMOTE_RESULTS}; then "
            f"mkdir -p {REMOTE_CAMPAIGN / 'attempts'}; "
            f"test ! -e {REMOTE_CAMPAIGN / 'attempts' / FAILED_ATTEMPT}; "
            f"mv {REMOTE_RESULTS} {REMOTE_CAMPAIGN / 'attempts' / FAILED_ATTEMPT}; fi; "
        )
    checks = (
        "set -e; mountpoint -q /workspace; "
        f"findmnt -no SOURCE /workspace | grep -Fq {shlex.quote(EXPECTED_VOLUME)}; "
        + archive +
        f"test ! -e {REMOTE_RESULTS}; "
        "if ! test -x /opt/l2d-venv/bin/python; then uv venv --python python3 /opt/l2d-venv; fi; "
        "uv pip install --python /opt/l2d-venv/bin/python "
        "'jax[cuda13]==0.9.0.1' 'optax==0.2.8' 'dfbench==0.3.2' "
        "'h5py==3.16.0' 'numpy==2.5.2' >/dev/null; "
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} /opt/l2d-venv/bin/python "
        "-c 'from lab.experiments.exp055.identity import require_expected_fingerprint; "
        "print(require_expected_fingerprint())'; "
        "nvidia-smi --query-gpu=name,memory.total --format=csv,noheader"
    )
    print(ssh(info, checks, timeout=600), flush=True)
    if archive_existing:
        remote_attempt = REMOTE_CAMPAIGN / "attempts" / FAILED_ATTEMPT
        local_attempt = LOCAL_CAMPAIGN / "attempts" / FAILED_ATTEMPT
        local_attempt.parent.mkdir(parents=True, exist_ok=True)
        command([
            "rsync", "-rtz", "--delete", "-e", rsync_ssh(info),
            f"root@{info['ssh']['ip']}:{remote_attempt}/", f"{local_attempt}/",
        ], timeout=120)


def _remote_path(seed: int, stage: str, arm: str | None) -> Path:
    base = REMOTE_RESULTS / f"topology{seed}" / f"optimizer{OPTIMIZER_SEED}"
    return base / ("prefix.json" if stage == "prefix" else f"tail-{arm}.json")


def _sync(info: dict, remote: Path, *, checkpoint: bool = False) -> Path:
    relative = remote.relative_to(REMOTE_RESULTS)
    local = LOCAL_RESULTS / relative
    local.parent.mkdir(parents=True, exist_ok=True)
    command([
        "rsync", "-rtz", "-e", rsync_ssh(info),
        f"root@{info['ssh']['ip']}:{remote}", str(local),
    ], timeout=120)
    remote_hash = ssh(info, f"sha256sum {shlex.quote(str(remote))} | cut -d' ' -f1")
    if hashlib.sha256(local.read_bytes()).hexdigest() != remote_hash:
        raise RuntimeError(f"row hash mismatch: {relative}")
    if checkpoint:
        remote_dir = remote.parent / "fork_state"
        local_dir = local.parent / "fork_state"
        command([
            "rsync", "-rtz", "--delete", "-e", rsync_ssh(info),
            f"root@{info['ssh']['ip']}:{remote_dir}/", f"{local_dir}/",
        ], timeout=120)
        manifest = json.loads((local_dir / "manifest.json").read_text())
        for entry in manifest["files"]:
            if hashlib.sha256((local_dir / entry["name"]).read_bytes()).hexdigest() != entry["sha256"]:
                raise RuntimeError(f"checkpoint hash mismatch: {entry['name']}")
    return local


def run_stage(info: dict, seed: int, stage: str, arm: str | None = None) -> None:
    args = [stage, "--topology-seed", str(seed), "--optimizer-seed", str(OPTIMIZER_SEED)]
    if arm is not None:
        args += ["--arm", arm]
    timeout = 770 if stage == "prefix" else 530
    label = f"seed{seed}-{stage}-{arm or 'prefix'}"
    remote_log = REMOTE_CAMPAIGN / "runtime" / f"{label}.log"
    cmd = (
        f"mkdir -p {remote_log.parent}; cd {REMOTE_ROOT}; "
        f"if ! PYTHONPATH={REMOTE_ROOT} timeout {timeout}s "
        "/opt/l2d-venv/bin/python -m lab.experiments.exp055.runner "
        + " ".join(shlex.quote(value) for value in args)
        + f" >{remote_log} 2>&1; then tail -n 200 {remote_log} >&2; exit 1; fi"
    )
    ssh(info, cmd, timeout=timeout + 20)
    remote = _remote_path(seed, stage, arm)
    local = _sync(info, remote, checkpoint=stage == "prefix")
    row = json.loads(local.read_text())
    print(
        f"EXP055_STAGE pod={info['id']} seed={seed} stage={stage} "
        f"arm={arm or 'prefix'} loss={row['best_feasible_loss']:.9f}", flush=True,
    )


def run_shard(info: dict, seeds: tuple[int, ...]) -> None:
    for seed in seeds:
        run_stage(info, seed, "prefix")
        order = (ARCHIVE_RESET, CONTINUE) if seed % 2 else (CONTINUE, ARCHIVE_RESET)
        for arm in order:
            run_stage(info, seed, "tail", arm)


def run_campaign(pods: list[dict]) -> dict:
    plan = work_plan((pods[0]["id"], pods[1]["id"]))
    by_id = {pod["id"]: pod for pod in pods}
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [
            pool.submit(run_shard, by_id[pod_id], seeds)
            for pod_id, (seeds, _seconds) in plan.items()
        ]
        for future in futures:
            future.result()
    command([
        str(ROOT / ".venv/bin/python"), "-m", "lab.experiments.exp055.summarize"
    ], timeout=60)
    return json.loads((LOCAL_RESULTS / "gate_report.json").read_text())


def main() -> None:
    require_expected_fingerprint()
    if LOCAL_RESULTS.exists():
        raise RuntimeError(f"local canonical results already exist: {LOCAL_RESULTS}")
    require_launch_budget()
    pods: list[dict] = []
    try:
        pods.append(create_pod("main", MAIN_POD_SECONDS))
        pods.append(create_pod("extension", EXTENSION_POD_SECONDS))
        sync_source(pods[0])
        prepare(pods[0], archive_existing=True)
        prepare(pods[1], archive_existing=False)
        report = run_campaign(pods)
        print(json.dumps(report, sort_keys=True), flush=True)
    finally:
        for pod in pods:
            stop_pod(pod["id"])


if __name__ == "__main__":
    main()

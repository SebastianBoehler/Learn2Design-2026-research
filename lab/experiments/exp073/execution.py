"""Remote setup and immutable task synchronization for EXP-073."""

from __future__ import annotations

import json
from pathlib import Path

from lab.experiments.exp069.remote import command, rsync_ssh, ssh, sync_tree
from lab.experiments.exp072 import protocol as exp072_protocol
from lab.experiments.exp072.runner import RESULTS as EXP072_RESULTS
from lab.experiments.exp072.runner import output_path as exp072_output_path

from . import protocol
from .identity import ROOT
from .runner import RESULTS, output_path

KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp073")
REMOTE_PYTHON = REMOTE_VENV / "bin/python"
TASK_TIMEOUT_BUFFER_SECONDS = 15 * 60


def parse_probe_output(output: str) -> dict:
    prefix = "PROBE_JSON="
    matches = [line[len(prefix) :] for line in output.splitlines() if line.startswith(prefix)]
    if len(matches) != 1:
        raise RuntimeError(f"GPU probe emitted {len(matches)} sentinel rows")
    return json.loads(matches[0])


def setup_command(source073: str, source072: str) -> str:
    return (
        "set -e; test \"$(df -Pk / | awk 'NR==2 {print $4}')\" -ge 10485760; "
        f"if ! test -x {REMOTE_PYTHON}; then python3 -m venv {REMOTE_VENV}; fi; "
        f"{REMOTE_PYTHON} -m pip install --quiet "
        "'jax[cuda12]==0.9.0.1' 'optax==0.2.8' 'dfbench==0.3.3' "
        "'h5py==3.16.0' 'numpy==2.4.6' >/dev/null; "
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} {REMOTE_PYTHON} -c \""
        "from lab.experiments.exp072.identity import require_source as r72; "
        "from lab.experiments.exp073.identity import require_source as r73; "
        f"print(r72('{source072}')); print(r73('{source073}'))\""
    )


def _rsync(info: dict, source: Path, destination: Path) -> None:
    src = f"{source}/" if source.is_dir() else str(source)
    dst = (
        f"root@{info['ssh']['ip']}:{destination}/"
        if source.is_dir()
        else f"root@{info['ssh']['ip']}:{destination}"
    )
    command(["rsync", "-rtz", "--exclude", "__pycache__", "-e", rsync_ssh(info, KEY), src, dst], timeout=300)


def prepare_remote(info: dict, source073: str, source072: str) -> dict:
    ssh(
        info,
        KEY,
        "if ! command -v rsync >/dev/null; then DEBIAN_FRONTEND=noninteractive "
        "apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rsync >/dev/null; fi",
        timeout=300,
    )
    frozen = ROOT / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"
    remote_exp072_parent = REMOTE_ROOT / EXP072_RESULTS.relative_to(ROOT).parent
    ssh(
        info,
        KEY,
        f"mkdir -p {REMOTE_ROOT} {REMOTE_ROOT / frozen.relative_to(ROOT).parent} {remote_exp072_parent}",
    )
    _rsync(info, ROOT / "lab", REMOTE_ROOT / "lab")
    _rsync(info, frozen, REMOTE_ROOT / frozen.relative_to(ROOT))
    _rsync(info, EXP072_RESULTS, REMOTE_ROOT / EXP072_RESULTS.relative_to(ROOT))
    ssh(info, KEY, setup_command(source073, source072), timeout=1200)
    probe_command = (
        f'cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} {REMOTE_PYTHON} -c "import json,jax; '
        "from lab.experiments.exp073.runner import _objective; "
        "from lab.experiments.exp072.runner import _initial_params; "
        f"o=_objective(140,600); p=_initial_params(o,{protocol.OPTIMIZER_SEED}); "
        "print('PROBE_JSON='+json.dumps({'backend':jax.devices()[0].platform,"
        "'device':str(jax.devices()[0]),'preclock_eval_count':o.eval_count,"
        "'n_params':int(p.size)}),flush=True)\""
    )
    probe = parse_probe_output(ssh(info, KEY, probe_command, timeout=300))
    if probe.get("backend") != "gpu" or probe.get("preclock_eval_count") != 0:
        raise RuntimeError(f"GPU zero-evaluation preflight failed: {probe}")
    return probe


def _run_remote(info: dict, module: str, seed: int, optimizer_seed: int, seconds: int, arm: str) -> None:
    timeout_seconds = seconds + TASK_TIMEOUT_BUFFER_SECONDS
    remote_command = (
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} "
        f"JAX_COMPILATION_CACHE_DIR=/workspace/.jax-cache timeout {timeout_seconds}s {REMOTE_PYTHON} "
        f"-m {module} --topology-seed {seed} --optimizer-seed {optimizer_seed} "
        f"--seconds {seconds} --arm {arm}"
    )
    ssh(info, KEY, remote_command, timeout=timeout_seconds + 30)


def run_resume_task(info: dict, seed: int, arm: str, source072: str) -> dict:
    destination = exp072_output_path(seed, arm)
    if not destination.is_file():
        _run_remote(
            info,
            "lab.experiments.exp073.resume_runner",
            seed,
            exp072_protocol.OPTIMIZER_SEED,
            exp072_protocol.task_seconds(seed),
            arm,
        )
        remote = REMOTE_ROOT / destination.parent.relative_to(ROOT)
        sync_tree(info, KEY, remote, destination.parent)
    row = json.loads(destination.read_text(encoding="utf-8"))
    from .resume_runner import _validate

    _validate(row, seed, exp072_protocol.OPTIMIZER_SEED, exp072_protocol.task_seconds(seed), arm)
    if row.get("campaign_source_fingerprint") != source072:
        raise RuntimeError("resumed EXP-072 row source mismatch")
    return row


def run_scaling_task(info: dict, seed: int, arm: str, source073: str) -> dict:
    destination = output_path(seed, arm)
    if not destination.is_file():
        _run_remote(info, "lab.experiments.exp073.runner", seed, protocol.OPTIMIZER_SEED, 600, arm)
        remote = REMOTE_ROOT / destination.parent.relative_to(ROOT)
        sync_tree(info, KEY, remote, destination.parent)
    row = json.loads(destination.read_text(encoding="utf-8"))
    from .gate import _validate_row

    _validate_row(row, source073)
    return row


def sync_all(info: dict) -> list[dict]:
    errors = []
    roots = (
        ROOT / "run_data/exp072_parallel_adam/results",
        RESULTS,
    )
    for local in roots:
        try:
            sync_tree(info, KEY, REMOTE_ROOT / local.relative_to(ROOT), local)
        except Exception as error:  # noqa: BLE001 - best-effort failure evidence sync
            errors.append({"path": str(local), "error_type": type(error).__name__, "error": str(error)})
    return errors

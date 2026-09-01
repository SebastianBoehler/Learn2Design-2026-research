"""Remote preparation, task execution, and immutable result synchronization."""

from __future__ import annotations

import json
from pathlib import Path

from lab.experiments.exp069.remote import command, rsync_ssh, ssh, sync_tree

from .identity import ROOT
from .protocol import BUDGET_SECONDS, OPTIMIZER_SEED
from .runner import RESULTS, output_path


KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp070")
REMOTE_PYTHON = REMOTE_VENV / "bin/python"
TASK_TIMEOUT_SECONDS = 27 * 60


def parse_probe_output(output: str) -> dict:
    prefix = "PROBE_JSON="
    matches = [line[len(prefix):] for line in output.splitlines() if line.startswith(prefix)]
    if len(matches) != 1:
        raise RuntimeError(f"GPU probe emitted {len(matches)} sentinel rows")
    return json.loads(matches[0])


def setup_command(source: str) -> str:
    return (
        "set -e; test \"$(df -Pk / | awk 'NR==2 {print $4}')\" -ge 10485760; "
        f"if ! test -x {REMOTE_PYTHON}; then python3 -m venv {REMOTE_VENV}; fi; "
        f"{REMOTE_PYTHON} -m pip install --quiet "
        "'jax[cuda12]==0.9.0.1' 'optax==0.2.8' 'dfbench==0.3.3' "
        "'cma==4.4.4' 'h5py==3.16.0' 'numpy==2.4.6' >/dev/null; "
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} {REMOTE_PYTHON} -c "
        f"\"from lab.experiments.exp070.identity import require_source; print(require_source('{source}'))\""
    )


def _rsync(info: dict, source: Path, destination: Path) -> None:
    src = f"{source}/" if source.is_dir() else str(source)
    dst = (
        f"root@{info['ssh']['ip']}:{destination}/"
        if source.is_dir()
        else f"root@{info['ssh']['ip']}:{destination}"
    )
    command(
        ["rsync", "-rtz", "--exclude", "__pycache__", "-e", rsync_ssh(info, KEY), src, dst],
        timeout=300,
    )


def prepare_remote(info: dict, source: str) -> dict:
    ssh(
        info,
        KEY,
        "if ! command -v rsync >/dev/null; then DEBIAN_FRONTEND=noninteractive "
        "apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rsync >/dev/null; fi",
        timeout=300,
    )
    ssh(info, KEY, f"mkdir -p {REMOTE_ROOT}")
    _rsync(info, ROOT / "lab", REMOTE_ROOT / "lab")
    ssh(info, KEY, setup_command(source), timeout=1200)
    probe_command = (
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} {REMOTE_PYTHON} -c \"import json,jax; "
        "from lab.experiments.exp070.runner import _objective,_initial_params; "
        "o=_objective(309,1200); p=_initial_params(o,70101); "
        "print('PROBE_JSON='+json.dumps({'backend':jax.devices()[0].platform,"
        "'device':str(jax.devices()[0]),'preclock_eval_count':o.eval_count,"
        "'n_params':int(p.size)}),flush=True)\""
    )
    probe = parse_probe_output(ssh(info, KEY, probe_command, timeout=300))
    if probe.get("backend") != "gpu" or probe.get("preclock_eval_count") != 0:
        raise RuntimeError(f"GPU zero-evaluation preflight failed: {probe}")
    return probe


def sync_seed(info: dict, seed: int) -> None:
    remote = REMOTE_ROOT / RESULTS.relative_to(ROOT) / f"topology{seed}"
    sync_tree(info, KEY, remote, RESULTS / f"topology{seed}")


def sync_wave(info: dict, seeds: tuple[int, ...]) -> None:
    for seed in seeds:
        try:
            sync_seed(info, seed)
        except BaseException:
            continue


def run_task(info: dict, seed: int, arm: str, source: str) -> dict:
    destination = output_path(seed, arm)
    if destination.is_file():
        row = json.loads(destination.read_text(encoding="utf-8"))
        if row.get("campaign_source_fingerprint") != source or row.get("status") != "success":
            raise RuntimeError(f"existing row cannot be resumed: {destination}")
        return row
    remote_command = (
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} timeout {TASK_TIMEOUT_SECONDS}s {REMOTE_PYTHON} "
        "-m lab.experiments.exp070.runner "
        f"--topology-seed {seed} --optimizer-seed {OPTIMIZER_SEED} "
        f"--seconds {BUDGET_SECONDS} --arm {arm}"
    )
    ssh(info, KEY, remote_command, timeout=TASK_TIMEOUT_SECONDS + 30)
    sync_seed(info, seed)
    row = json.loads(destination.read_text(encoding="utf-8"))
    if row.get("status") != "success" or row.get("campaign_source_fingerprint") != source:
        raise RuntimeError(f"synced row failed identity or lifecycle validation: {destination}")
    return row

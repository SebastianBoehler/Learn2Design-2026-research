"""Remote setup and immutable task synchronization for EXP-072."""

from __future__ import annotations

import json
from pathlib import Path

from lab.experiments.exp069.remote import command, rsync_ssh, ssh, sync_tree

from . import protocol
from .identity import ROOT
from .runner import RESULTS, output_path

KEY = Path("/Users/sebastianboehler/.runpod/ssh/runpodctl-ssh-key")
REMOTE_ROOT = Path("/workspace/Learn2Design-2026")
REMOTE_VENV = Path("/opt/l2d-exp072")
REMOTE_PYTHON = REMOTE_VENV / "bin/python"
TASK_TIMEOUT_BUFFER_SECONDS = 15 * 60


def parse_probe_output(output: str) -> dict:
    prefix = "PROBE_JSON="
    matches = [line[len(prefix) :] for line in output.splitlines() if line.startswith(prefix)]
    if len(matches) != 1:
        raise RuntimeError(f"GPU probe emitted {len(matches)} sentinel rows")
    return json.loads(matches[0])


def setup_command(source: str) -> str:
    return (
        "set -e; test \"$(df -Pk / | awk 'NR==2 {print $4}')\" -ge 10485760; "
        f"if ! test -x {REMOTE_PYTHON}; then python3 -m venv {REMOTE_VENV}; fi; "
        f"{REMOTE_PYTHON} -m pip install --quiet "
        "'jax[cuda12]==0.9.0.1' 'optax==0.2.8' 'dfbench==0.3.3' "
        "'h5py==3.16.0' 'numpy==2.4.6' >/dev/null; "
        f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} {REMOTE_PYTHON} -c "
        f"\"from lab.experiments.exp072.identity import require_source; print(require_source('{source}'))\""
    )


def _rsync(info: dict, source: Path, destination: Path) -> None:
    src = f"{source}/" if source.is_dir() else str(source)
    dst = f"root@{info['ssh']['ip']}:{destination}/" if source.is_dir() else f"root@{info['ssh']['ip']}:{destination}"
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
    frozen = ROOT / ".weco/overnight_a100/submission_candidate_archive20_archive60/submission.py"
    ssh(info, KEY, f"mkdir -p {REMOTE_ROOT} {REMOTE_ROOT / frozen.relative_to(ROOT).parent}")
    _rsync(info, ROOT / "lab", REMOTE_ROOT / "lab")
    _rsync(info, frozen, REMOTE_ROOT / frozen.relative_to(ROOT))
    ssh(info, KEY, setup_command(source), timeout=1200)
    probe_command = (
        f'cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} {REMOTE_PYTHON} -c "import json,jax; '
        "from lab.experiments.exp072.runner import _objective,_initial_params; "
        f"o=_objective(140,600); p=_initial_params(o,{protocol.OPTIMIZER_SEED}); "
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


def run_task(info: dict, seed: int, arm: str, source: str) -> dict:
    destination = output_path(seed, arm)
    seconds = protocol.task_seconds(seed)
    if not destination.is_file():
        timeout_seconds = seconds + TASK_TIMEOUT_BUFFER_SECONDS
        remote_command = (
            f"cd {REMOTE_ROOT}; PYTHONPATH={REMOTE_ROOT} "
            f"JAX_COMPILATION_CACHE_DIR=/workspace/.jax-cache timeout {timeout_seconds}s {REMOTE_PYTHON} "
            "-m lab.experiments.exp072.runner "
            f"--topology-seed {seed} --optimizer-seed {protocol.OPTIMIZER_SEED} "
            f"--seconds {seconds} --arm {arm}"
        )
        ssh(info, KEY, remote_command, timeout=timeout_seconds + 30)
        sync_seed(info, seed)
    row = json.loads(destination.read_text(encoding="utf-8"))
    if row.get("status") != "success" or row.get("campaign_source_fingerprint") != source:
        raise RuntimeError(f"synced row failed identity or lifecycle validation: {destination}")
    return row

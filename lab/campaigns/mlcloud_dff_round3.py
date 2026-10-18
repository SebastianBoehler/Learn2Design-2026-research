"""ML Cloud A100 adapter for the differometor-fast round-3 latency/parity/speed study.

One Slurm job: verify staged sources, build a private Python 3.12 venv, persist an
immutable runtime probe, run the three frozen bench_round3 stages, then write the
result manifest that the controller hashes as ``result_path``.
"""

from __future__ import annotations

import argparse
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import shlex
import socket
import subprocess
import sys

from .durable_artifacts import write_bytes_durable_no_clobber, write_json_durable_no_clobber
from .slurm_spec import SlurmJobSpec

EXPERIMENT = "DFF-R3-A100-001"
UV_VERSION = "0.9.5"
PYTHON = "3.12"
REQUIREMENTS = ("jax[cuda12]==0.9.0.1", "differometor==0.0.5", "dfbench==0.3.3")
SOURCE_FILES = ("lab.tar", "differometor-fast.tar.gz", "constraints.txt", "preregistration.json")
LATENCY_VARIANTS = ("differometor", "v1", "r3-root96", "r3-root128", "r3-refine1", "r3-scan",
                    "r3-inv-root96", "r3-inv-scan")
PARITY_VARIANTS = ("v1", "v1-norefine", "r3-root32", "r3-root64", "r3-root96", "r3-root128", "r3-concat",
                   "r3-scan", "r3-inv-root32", "r3-inv-root96", "r3-refine1")
LATENCY_OUT = "results_round3_latency_gpu.json"
GPU_OUT = "results_round3_gpu.json"
RESULT_FILES = (LATENCY_OUT, GPU_OUT, "runtime_probe.json")
# follow-up of job 2974830: resume parity from its rows (bench_round3 skips finished topologies)
FOLLOWUP_SPEED_VARIANTS = ("differometor", "v1", "r3-refine1", "r3-root96")
PRIOR_GPU = "prior_results_round3_gpu.json"


def stage_arguments(designs: Path, profile: str = "full") -> dict[str, list[str]]:
    if profile == "followup":
        return {
            "b": ["--stages", "parity", "--variants", *PARITY_VARIANTS, "--designs", str(designs), "--out", GPU_OUT],
            "c": ["--stages", "speed", "overhead", "--variants", *FOLLOWUP_SPEED_VARIANTS, "--gate",
                  "--batches", "8", "32", "--out", GPU_OUT],
        }
    if profile != "full":
        raise ValueError(f"unknown stage profile: {profile}")
    return {
        "a": ["--stages", "latency", "wrapper", "--xla-sets", "default", "cmdbuf", "--variants", *LATENCY_VARIANTS,
              "--latency-batches", "1", "2", "4", "8", "--out", LATENCY_OUT],
        "b": ["--stages", "parity", "--variants", *PARITY_VARIANTS, "--designs", str(designs), "--out", GPU_OUT],
        "c": ["--stages", "speed", "overhead", "--variants", "differometor", *PARITY_VARIANTS, "--gate",
              "--batches", "8", "32", "64", "128", "--out", GPU_OUT],
    }


def source_manifest(control: Path, designs: Path) -> dict[str, object]:
    files = {name: hashlib.sha256((control / name).read_bytes()).hexdigest() for name in SOURCE_FILES}
    for path in sorted(designs.parent.iterdir()):  # every staged input, the design file included
        files[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return {"schema": "learn2design.dff-r3-sources.v1", "experiment": EXPERIMENT, "sha256": files}


def render_batch(spec: SlurmJobSpec, *, source_sha256: str, dff_dir: str, profile: str = "full") -> bytes:
    spec.validate()
    c = spec.campaign_dir
    mod = f"PYTHONPATH={shlex.quote(str(c / 'repo'))}"
    adapter = "-m lab.campaigns.mlcloud_dff_round3"
    stages = stage_arguments(c / "input" / "weak_designs.jsonl", profile)
    bench = f'"$PY" {shlex.quote(str(c / "src" / dff_dir / "scripts" / "bench_round3.py"))}'
    lines = [
        "#!/usr/bin/env bash",
        f"#SBATCH --job-name={spec.job_name}",
        f"#SBATCH --account={spec.account}",
        f"#SBATCH --partition={spec.partition}",
        f"#SBATCH --qos={spec.qos}",
        f"#SBATCH --comment={spec.submission_nonce}",
        f"#SBATCH --nodes={spec.nodes}",
        f"#SBATCH --ntasks={spec.tasks}",
        f"#SBATCH --gpus={spec.gpus}",
        f"#SBATCH --cpus-per-task={spec.cpus}",
        f"#SBATCH --mem={spec.memory}",
        f"#SBATCH --time={spec.time_limit}",
        f"#SBATCH --output={spec.stdout_path}",
        f"#SBATCH --error={spec.stderr_path}",
        f"#SBATCH --chdir={spec.campaign_dir}",
        "set -euo pipefail",
        "umask 077",
        f"C={shlex.quote(str(c))}",
        'export XDG_CACHE_HOME="$C/env/cache" UV_CACHE_DIR="$C/env/cache/uv" PIP_CACHE_DIR="$C/env/cache/pip"',
        'export UV_PYTHON_INSTALL_DIR="$C/env/python" UV_PYTHON_PREFERENCE=only-managed PYTHONNOUSERSITE=1',
        "export XLA_PYTHON_CLIENT_PREALLOCATE=false PIP_DISABLE_PIP_VERSION_CHECK=1",
        'PY="$C/env/venv/bin/python"',
        f"{mod} /usr/bin/python3 {adapter} verify --campaign \"$C\" --source-sha256 {source_sha256}",
        # the controller creates the private result_path parent before submission; it must still be empty
        'mkdir -m 700 "$C/env" "$C/src"',
        'test -d "$C/results" && test -z "$(ls -A "$C/results")"',
        *([f'cp "$C/input/{PRIOR_GPU}" "$C/results/{GPU_OUT}"'] if profile == "followup" else []),
        'tar -xzf "$C/control/differometor-fast.tar.gz" -C "$C/src"',
        '/usr/bin/python3.11 -m venv "$C/env/bootstrap"',
        f'"$C/env/bootstrap/bin/python" -m pip install --no-input uv=={UV_VERSION}',
        f'"$C/env/bootstrap/bin/uv" venv --python {PYTHON} "$C/env/venv"',
        f'"$C/env/bootstrap/bin/uv" pip install --python "$PY" -c "$C/control/constraints.txt" '
        + " ".join(shlex.quote(r) for r in REQUIREMENTS) + ' "$C/control/differometor-fast.tar.gz"',
        'cd "$C/results"',
        f'{mod} "$PY" {adapter} probe --campaign "$C" --task-id {spec.task_id} --source-sha256 {source_sha256}',
    ]
    for stage, arguments in stages.items():
        mark = f'{mod} "$PY" {adapter} mark --campaign "$C" --stage {stage}'
        body = (f"rc_{stage}=0; {mark} --event start; {bench} {shlex.join(arguments)} || rc_{stage}=$?; "
                f'{mark} --event end --rc "$rc_{stage}"')
        # speed reads the parity gate from the same file, so it runs only after a clean parity stage
        lines += [f'rc_c=skipped; if [ "$rc_b" = 0 ]; then {body}; fi' if stage == "c" else body]
    lines += [
        f'{mod} "$PY" {adapter} manifest --campaign "$C" --rc ' + " ".join(f'{k}="$rc_{k}"' for k in stages),
        " && ".join(f'test "$rc_{k}" = 0' for k in stages),
    ]
    return ("\n".join(lines) + "\n").encode()


def prepare_plan(output_dir: Path, *, task_id: str, submission_nonce: str, cluster: str, user: str, account: str,
                 partition: str, qos: str, remote_campaign: Path, source_sha256: str, dff_dir: str, cpus: int,
                 memory: str, time_limit: str, controller_timeout_seconds: int,
                 profile: str = "full") -> SlurmJobSpec:
    draft = SlurmJobSpec(
        task_id=task_id, experiment=EXPERIMENT, submission_nonce=submission_nonce, cluster=cluster, user=user,
        account=account, partition=partition, qos=qos, job_name=submission_nonce, campaign_dir=remote_campaign,
        stdout_path=remote_campaign / "logs" / "%j.out", stderr_path=remote_campaign / "logs" / "%j.err",
        result_path=remote_campaign / "results" / "manifest.json", source_sha256=source_sha256,
        script_sha256="0" * 64, nodes=1, tasks=1, gpus=1, cpus=cpus, memory=memory, time_limit=time_limit,
        controller_timeout_seconds=controller_timeout_seconds,
    )
    batch = render_batch(draft, source_sha256=source_sha256, dff_dir=dff_dir, profile=profile)
    spec = replace(draft, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    write_bytes_durable_no_clobber(output_dir / "job.sbatch", batch)
    write_json_durable_no_clobber(output_dir / "spec.json", spec.as_dict())
    return spec


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _sha(path: Path) -> str | None:
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None


def verify(campaign: Path, source_sha256: str) -> dict[str, object]:
    raw = (campaign / "control" / "source-manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != source_sha256:
        raise RuntimeError("source manifest hash mismatch")
    expected = json.loads(raw)
    actual = source_manifest(campaign / "control", campaign / "input" / "weak_designs.jsonl")
    if actual != expected:
        raise RuntimeError("staged source file hash mismatch")
    return actual


def _run(argv: list[str]) -> str:
    return subprocess.run(argv, check=True, capture_output=True, text=True, timeout=120).stdout.strip()


def probe(campaign: Path, task_id: str, source_sha256: str) -> dict[str, object]:
    import jax  # noqa: PLC0415 - only on the compute node, inside the venv
    from importlib import metadata  # noqa: PLC0415

    sources = verify(campaign, source_sha256)
    gpu = [f.strip() for f in _run(["nvidia-smi", "--query-gpu=name,uuid,memory.total,driver_version",
                                    "--format=csv,noheader,nounits"]).split(",")]
    freeze = _run([str(campaign / "env/bootstrap/bin/uv"), "pip", "freeze", "--python", sys.executable])
    versions = {}
    for p in ("jax", "jaxlib", "jax-cuda12-plugin", "jax-cuda12-pjrt", "differometor", "dfbench",
              "differometor-fast", "numpy"):
        try:
            versions[p] = metadata.version(p)
        except metadata.PackageNotFoundError:
            versions[p] = None
    devices = jax.devices()
    gates = {
        "backend_gpu": jax.default_backend() == "gpu",
        "one_device": len(devices) == 1 and len(gpu) == 4,
        "a100": "A100" in gpu[0],
        "python_3_12": platform.python_version().startswith("3.12."),
        "pins": (versions["jax"], versions["jaxlib"], versions["differometor"], versions["dfbench"])
        == ("0.9.0.1", "0.9.0.1", "0.0.5", "0.3.3"),
    }
    env_keys = ("SLURM_JOB_ID", "SLURM_CLUSTER_NAME", "SLURM_JOB_ACCOUNT", "SLURM_JOB_PARTITION", "SLURM_JOB_QOS",
                "SLURM_JOB_NODELIST", "SLURM_CPUS_PER_TASK", "SLURM_MEM_PER_NODE", "SLURM_GPUS",
                "CUDA_VISIBLE_DEVICES", "XLA_FLAGS", "XLA_PYTHON_CLIENT_PREALLOCATE")
    row: dict[str, object] = {
        "schema": "learn2design.dff-r3-runtime-probe.v1", "experiment": EXPERIMENT, "task_id": task_id,
        "recorded_at": _now(), "host": socket.gethostname(), "env": {k: os.environ.get(k) for k in env_keys},
        "gpu": dict(zip(("name", "uuid", "memory_mib", "driver"), gpu)),
        "cuda_header": _run(["nvidia-smi"]).splitlines()[2:3], "jax_devices": [str(d) for d in devices],
        "os": platform.platform(), "kernel": platform.release(), "cpu": platform.processor() or _cpu_model(),
        "python": platform.python_version(), "versions": versions,
        "freeze_sha256": hashlib.sha256(freeze.encode()).hexdigest(), "freeze": freeze.splitlines(),
        "sources": sources, "source_sha256": source_sha256,
        "seeds": {"speed_topology_seed": 1491006541,
                  "parity_topology_seeds": [1491006541, 42, 2026, 1428616627, 2140138500],
                  "design_topology_seed": 2140138500, "optimizer_seeds": None, "batch_z_rng": [1, 2]},
        "runtime": {"x64": bool(getattr(jax.config, "jax_enable_x64", False)),
                    "compilation_cache_dir": getattr(jax.config, "jax_compilation_cache_dir", None),
                    "deterministic_ops": None, "initial_compile_cache": "empty (fresh venv, no persistent cache)"},
        "gates": gates,
    }
    write_json_durable_no_clobber(campaign / "results" / "runtime_probe.json", row)
    if not all(gates.values()):
        raise RuntimeError(f"runtime probe gate failed: {gates}")
    return row


def _cpu_model() -> str:
    for line in Path("/proc/cpuinfo").read_text().splitlines():
        if line.startswith("model name"):
            return line.split(":", 1)[1].strip()
    return ""


def mark(campaign: Path, stage: str, event: str, rc: str | None) -> None:
    row = {"schema": "learn2design.dff-r3-stage.v1", "stage": stage, "event": event, "rc": rc, "at": _now(),
           "results_sha256": {n: _sha(campaign / "results" / n) for n in RESULT_FILES}}
    write_json_durable_no_clobber(campaign / "results" / "stages" / f"{stage}-{event}.json", row)


def manifest(campaign: Path, rcs: dict[str, str]) -> dict[str, object]:
    results = campaign / "results"
    stages = sorted(p.name for p in (results / "stages").glob("*.json"))
    row = {"schema": "learn2design.dff-r3-manifest.v1", "experiment": EXPERIMENT, "ended_at": _now(),
           "stage_rc": rcs, "status": "success" if set(rcs.values()) == {"0"} else "failed",
           "sha256": {**{n: _sha(results / n) for n in RESULT_FILES},
                      **{f"stages/{n}": _sha(results / "stages" / n) for n in stages}}}
    write_json_durable_no_clobber(results / "manifest.json", row)
    return row


def main() -> None:
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="action", required=True)
    for name in ("verify", "probe", "mark", "manifest"):
        p = sub.add_parser(name)
        p.add_argument("--campaign", type=Path, required=True)
        if name in {"verify", "probe"}:
            p.add_argument("--source-sha256", required=True)
        if name == "probe":
            p.add_argument("--task-id", required=True)
        if name == "mark":
            p.add_argument("--stage", choices=("a", "b", "c"), required=True)
            p.add_argument("--event", choices=("start", "end"), required=True)
            p.add_argument("--rc")
        if name == "manifest":
            p.add_argument("--rc", nargs="+", required=True)
    a = parser.parse_args()
    if a.action == "verify":
        verify(a.campaign, a.source_sha256)
    elif a.action == "probe":
        probe(a.campaign, a.task_id, a.source_sha256)
    elif a.action == "mark":
        mark(a.campaign, a.stage, a.event, a.rc)
    else:
        manifest(a.campaign, dict(item.split("=", 1) for item in a.rc))


if __name__ == "__main__":
    main()

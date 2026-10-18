from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

import pytest

from lab.campaigns import mlcloud_dff_round3 as dff
from lab.campaigns.slurm_spec import SlurmJobSpec

CAMPAIGN = Path("/mnt/lustre/work/gehler/u/learn2design/dff-r3-test")


def _plan(tmp_path: Path) -> SlurmJobSpec:
    return dff.prepare_plan(
        tmp_path / "package", task_id="dff-r3-test", submission_nonce="l2d-dffr3-test-0001", cluster="galvani",
        user="u", account="gehler", partition="a100-galvani", qos="vs", remote_campaign=CAMPAIGN,
        source_sha256="a" * 64, dff_dir="differometor-fast-5cdb310", cpus=4, memory="48G",
        time_limit="10:00:00", controller_timeout_seconds=10 * 3600 + 86_400,
    )


def test_plan_freezes_resources_paths_and_script_hash(tmp_path: Path) -> None:
    spec = _plan(tmp_path)
    batch = (tmp_path / "package" / "job.sbatch").read_bytes()
    assert spec.script_sha256 == hashlib.sha256(batch).hexdigest()
    assert SlurmJobSpec.from_dict(json.loads((tmp_path / "package" / "spec.json").read_text())) == spec
    text = batch.decode()
    for line in ("#SBATCH --qos=vs", "#SBATCH --gpus=1", "#SBATCH --cpus-per-task=4", "#SBATCH --mem=48G",
                 "#SBATCH --time=10:00:00", "#SBATCH --comment=l2d-dffr3-test-0001", "set -euo pipefail",
                 "umask 077"):
        assert line in text.splitlines()
    assert spec.result_path == CAMPAIGN / "results" / "manifest.json"
    with pytest.raises(FileExistsError):
        _plan(tmp_path)


def test_stage_commands_match_the_frozen_study(tmp_path: Path) -> None:
    text = (_plan(tmp_path) and (tmp_path / "package" / "job.sbatch").read_text())
    a, b, c = (line for line in text.splitlines() if "bench_round3.py" in line)
    assert "--stages latency wrapper --xla-sets default cmdbuf --variants differometor v1 r3-root96" in a
    assert "--latency-batches 1 2 4 8 --out results_round3_latency_gpu.json" in a
    assert f"--designs {CAMPAIGN}/input/weak_designs.jsonl --out results_round3_gpu.json" in b
    assert "r3-inv-root32 r3-inv-root96 r3-refine1" in b
    assert c.startswith('rc_c=skipped; if [ "$rc_b" = 0 ]; then')
    assert "--stages speed overhead --variants differometor v1 v1-norefine" in c and "--gate" in c
    order = [text.index(k) for k in (" verify ", "venv --python", " probe ", "rc_a=0", "rc_b=0", "rc_c=0", " manifest ")]
    assert order == sorted(order)


def test_batch_script_is_valid_bash(tmp_path: Path) -> None:
    _plan(tmp_path)
    subprocess.run(["bash", "-n", str(tmp_path / "package" / "job.sbatch")], check=True)


def test_script_accepts_the_controller_created_results_dir(tmp_path: Path) -> None:
    # job 2974828 failed: slurm_job_validation creates result_path.parent before sbatch
    _plan(tmp_path)
    lines = (tmp_path / "package" / "job.sbatch").read_text().splitlines()
    assert not any(line.startswith("mkdir") and "results" in line for line in lines)
    assert 'test -d "$C/results" && test -z "$(ls -A "$C/results")"' in lines


def _stage(tmp_path: Path) -> tuple[Path, str]:
    campaign = tmp_path / "c"
    (campaign / "control").mkdir(parents=True)
    (campaign / "input").mkdir()
    for name in dff.SOURCE_FILES:
        (campaign / "control" / name).write_bytes(name.encode())
    (campaign / "input" / "weak_designs.jsonl").write_text("{}\n")
    raw = json.dumps(dff.source_manifest(campaign / "control", campaign / "input" / "weak_designs.jsonl")).encode()
    (campaign / "control" / "source-manifest.json").write_bytes(raw)
    return campaign, hashlib.sha256(raw).hexdigest()


def test_verify_fails_closed_on_any_changed_source(tmp_path: Path) -> None:
    campaign, sha = _stage(tmp_path)
    dff.verify(campaign, sha)
    with pytest.raises(RuntimeError, match="source manifest hash"):
        dff.verify(campaign, "b" * 64)
    (campaign / "input" / "weak_designs.jsonl").write_text("{\"x\": 1}\n")
    with pytest.raises(RuntimeError, match="staged source"):
        dff.verify(campaign, sha)


def test_marks_and_manifest_are_no_clobber_and_hash_results(tmp_path: Path) -> None:
    campaign, _ = _stage(tmp_path)
    (campaign / "results").mkdir()
    (campaign / "results" / dff.LATENCY_OUT).write_text("{}")
    dff.mark(campaign, "a", "start", None)
    dff.mark(campaign, "a", "end", "0")
    with pytest.raises(FileExistsError):
        dff.mark(campaign, "a", "end", "0")
    row = dff.manifest(campaign, {"a": "0", "b": "1", "c": "skipped"})
    assert row["status"] == "failed"
    assert row["sha256"][dff.LATENCY_OUT] == hashlib.sha256(b"{}").hexdigest()
    assert row["sha256"][dff.GPU_OUT] is None
    assert set(row["sha256"]) >= {"stages/a-start.json", "stages/a-end.json"}


def test_followup_profile_resumes_parity_and_runs_reduced_speed(tmp_path: Path) -> None:
    dff.prepare_plan(
        tmp_path / "package", task_id="dff-r3-test-03", submission_nonce="l2d-dffr3-test-0003", cluster="galvani",
        user="u", account="gehler", partition="a100-galvani", qos="vs", remote_campaign=CAMPAIGN,
        source_sha256="a" * 64, dff_dir="differometor-fast-5cdb310", cpus=4, memory="48G",
        time_limit="12:00:00", controller_timeout_seconds=12 * 3600 + 86_400, profile="followup",
    )
    text = (tmp_path / "package" / "job.sbatch").read_text()
    subprocess.run(["bash", "-n", str(tmp_path / "package" / "job.sbatch")], check=True)
    lines = text.splitlines()
    benches = [line for line in lines if "bench_round3.py" in line]
    assert len(benches) == 2 and "latency" not in text
    b, c = benches
    assert "--stages parity" in b and f"--designs {CAMPAIGN}/input/weak_designs.jsonl" in b
    assert "--parity-seeds" not in b  # all five topologies; the three finished ones are resumed, not rerun
    assert "--variants differometor v1 r3-refine1 r3-root96 --gate --batches 8 32 --out" in c
    prior = f'cp "$C/input/{dff.PRIOR_GPU}" "$C/results/{dff.GPU_OUT}"'
    assert lines.index(prior) == lines.index('test -d "$C/results" && test -z "$(ls -A "$C/results")"') + 1
    assert 'manifest --campaign "$C" --rc b="$rc_b" c="$rc_c"' in text
    assert lines[-1] == 'test "$rc_b" = 0 && test "$rc_c" = 0'


def test_source_manifest_hashes_every_staged_input(tmp_path: Path) -> None:
    campaign, sha = _stage(tmp_path)
    (campaign / "input" / dff.PRIOR_GPU).write_text("{}")
    with pytest.raises(RuntimeError, match="staged source"):
        dff.verify(campaign, sha)
    assert dff.PRIOR_GPU in dff.source_manifest(campaign / "control", campaign / "input" / "weak_designs.jsonl")["sha256"]


def test_unknown_profile_is_rejected() -> None:
    with pytest.raises(ValueError, match="unknown stage profile"):
        dff.stage_arguments(Path("/x"), "speedy")

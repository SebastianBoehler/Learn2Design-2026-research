"""Freeze Ferranti probe-selector tasks and fit the small target-probe model."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex
import sqlite3

import numpy as np

from lab.campaigns.slurm_spec import SlurmJobSpec
from worker import features

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
F2 = PROJECT / ".journal/day-review-20261011/fused2"
DATA = F2 / "data"
REMOTE = Path("/weka/gehler/gfh527/learn2design/probe-selector-20261202")
LAB = REMOTE.parent / "lab"


def build_model():
    p = DATA / "lp1-20261031/features.npz"
    with np.load(p) as dataset:
        names = list(dataset["meta_names"])
        meta = dataset["meta"]
        target = meta[:, names.index("target")].astype(int)
        use = np.char.startswith(dataset["cases"][target], "r3-")
        later = meta[:, names.index("m300")]
        use &= np.isfinite(later) & (later < 1000)
        x = features(meta[use, names.index("m20")], meta[use, names.index("m50")])
        y = np.clip(later[use], -2, 8)
    rng = np.random.default_rng(20261202)
    hidden = rng.normal(0, 0.6, (3, 12))
    offset = rng.normal(0, 0.4, 12)
    z = np.column_stack((x, np.tanh(x @ hidden + offset), np.ones(len(x))))
    _, indices, counts = np.unique(target[use], return_inverse=True, return_counts=True)
    wt = 1 / counts[indices]
    coef = np.linalg.solve(z.T @ (wt[:, None] * z) + .05 * np.eye(z.shape[1]), z.T @ (wt * y))
    np.savez(HERE / "model.npz", hidden=hidden, offset=offset, coef=coef)
    return dict(training_rows=int(use.sum()), training_targets=len(counts), training_sha256=sha(p))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_cases():
    import sys
    sys.path.insert(0, str(F2))
    from s2ft_base import own_orbit
    f4 = DATA / "hx4-20261128/fresh4-cases.json"
    cases = json.loads(f4.read_text())["cases"][:3]
    assert [r["case"] for r in cases] == ["f4-c1", "f4-c2", "f4-c3"]
    with sqlite3.connect(f"file:{DATA / 'lab/atlas/atlas.sqlite'}?mode=ro", uri=True) as db:
        topo = dict(db.execute("select topology_seed,topology from topologies"))
    r4_seeds = [int(l.split()[1]) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()]
    excluded = set().union(*(own_orbit(topo[i]) for i in r4_seeds), *(own_orbit(c["topology"]) for c in cases))
    return {case["case"]: dict(case, excluded_orbits=sorted(excluded)) for case in cases}


def script(spec, case):
    cmd = shlex.join([str(LAB / "venv-cu12/bin/python"), str(REMOTE / "payload/worker.py"), case, str(spec.campaign_dir)])
    return f"""#!/bin/bash
#SBATCH --job-name={spec.job_name}
#SBATCH --account={spec.account}
#SBATCH --partition={spec.partition}
#SBATCH --qos={spec.qos}
#SBATCH --comment={spec.submission_nonce}
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --gpus=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=01:00:00
#SBATCH --output={spec.stdout_path}
#SBATCH --error={spec.stderr_path}
#SBATCH --chdir={spec.campaign_dir}
set -euo pipefail
umask 077
cd {REMOTE}/payload
sha256sum -c SHA256SUMS
sha256sum -c remote-dependencies.sha256
export DIFO_SOURCE_SHA={spec.source_sha256}
export DIFO_ENV_SHA=$(sha256sum remote-dependencies.sha256 | cut -d' ' -f1)
export PYTHONPATH={REMOTE}/controller:{LAB}/dff/src:{LAB}/fused2
export JAX_PLATFORMS=cuda JAX_ENABLE_X64=true XLA_PYTHON_CLIENT_PREALLOCATE=false PYTHONUNBUFFERED=1
cd {LAB}/fused2
exec {cmd}
"""


def main():
    receipt = build_model()
    cases = test_cases()
    (HERE / "cases.json").write_text(json.dumps(cases, indent=2))
    paths = ("worker.py", "plan.py", "model.npz", "cases.json", "protocol.md", "remote-dependencies.sha256")
    manifest = "".join(f"{sha(HERE / name)}  {name}\n" for name in paths)
    (HERE / "SHA256SUMS").write_text(manifest)
    source = sha(HERE / "SHA256SUMS")
    (HERE / "training.json").write_text(json.dumps(dict(receipt, payload_manifest_sha256=source), indent=2))
    for case in cases:
        tag = f"probe-20261202-{case}"
        d = REMOTE / case
        spec = SlurmJobSpec(task_id=tag, experiment="PROBE-SELECTOR-20261202", submission_nonce=tag, cluster="ferranti",
                           user="gfh527", account="gehler", partition="h100-ferranti", qos="normal", job_name=tag,
                           campaign_dir=d, stdout_path=d / "logs/%j.out", stderr_path=d / "logs/%j.err",
                           result_path=d / "result.json", source_sha256=source, script_sha256="0"*64,
                           nodes=1, tasks=1, gpus=1, cpus=8, memory="64G", time_limit="01:00:00",
                           controller_timeout_seconds=10800)
        batch = script(spec, case)
        spec = replace(spec, script_sha256=hashlib.sha256(batch.encode()).hexdigest())
        spec.validate()
        out = HERE / case
        out.mkdir()
        (out / "spec.json").write_text(json.dumps(spec.as_dict(), indent=2))
        (out / "job.sbatch").write_text(batch)


if __name__ == "__main__":
    main()

"""Independently verify all retained trace rows and bind the matched replay inputs."""

from hashlib import sha256
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OVERNIGHT = HERE.parent
FIELDS = ("logits", "moment", "second_moment", "best", "best_logits")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def verify(cluster, user, job, checkpoint, ids):
    root = OVERNIGHT / cluster
    spec = read(root / "control/spec.json")
    identity, submission, terminal, outcome, aggregate = [
        read(root / f"{name}.json")
        for name in ("identity", "submission", "terminal", "outcome", "result")
    ]
    for record in (identity, submission, terminal, outcome):
        assert (record["cluster"], record["user"], record["job_id"]) == (cluster, user, job)
        assert all(record[key] == spec[key] for key in ("source_sha256", "script_sha256", "submission_nonce"))
    assert terminal["state"] == outcome["state"] == "COMPLETED"
    assert terminal["exit_code"] == outcome["exit_code"] == "0:0"
    assert terminal["result_sha256"] == outcome["result_sha256"] == digest(root / "result.json")
    assert aggregate["job_id"] == job and aggregate["status"] == "success"
    assert spec["script_sha256"] == digest(root / "control/job.sbatch")
    assert spec["source_sha256"] == digest(root / "SHA256SUMS")
    for line in (root / "SHA256SUMS").read_text().splitlines():
        expected, member = line.split()
        assert digest(root / member) == expected
    config = read(root / "input.json")
    assert config["checkpoint_sha256"] == digest(root / "checkpoint.npz") == checkpoint
    logs = {}
    stdout = root / "logs" / f"{job}.out"
    stderr = root / "logs" / f"{job}.err"
    for path in (stdout, stderr):
        logs[path.name] = digest(path)
    assert stderr.stat().st_size == 0
    for line in (root / "dependencies.sha256").read_text().splitlines():
        _, member = line.split()
        assert f"{member}: OK" in stdout.read_text().splitlines()
    results, runtime = {}, {}
    for mode, flags in (("default", ""), ("deterministic", "--xla_gpu_deterministic_ops=true")):
        path = root / f"{mode}.json"
        data = read(path)
        header = read(root / f"runtime-{mode}.json")
        assert all(data[key] == value for key, value in header.items())
        assert aggregate["mode_sha256"][mode] == digest(path)
        assert data["status"] == "success" and data["flags"] == flags
        assert data["job_id"] == job and data["cluster"] == cluster and data["mode"] == mode
        assert data["input_sha"] == checkpoint and data["candidate_ids"] == ids
        assert data["source_sha"] == spec["source_sha256"]
        assert data["topology_seed"] == config["seed"] and data["optimizer_seed"] == config["optimizer_seed"]
        rows = data["rows"]
        assert [r["step"] for r in rows] == list(range(50, 83))
        keys = ("max_feasible_loss_delta", "max_logit_delta", "max_relative_gradient_delta",
                "feasible_mismatches", "nonfinite_gradient_mismatches")
        assert all(all(np.isfinite(row[key]) and row[key] >= 0 for key in keys) for row in rows)
        assert all(r["nonfinite_gradient_counts"] == [0, 0] for r in rows)
        maxima = {key: max(row[key] for row in rows) for key in keys}
        assert rows[0]["max_logit_delta"] == 0
        if mode == "deterministic":
            assert not any(maxima.values()) and all(r["gradient_equal"] for r in rows)
        else:
            assert not rows[0]["gradient_equal"] and rows[0]["max_feasible_loss_delta"] > 0
            assert rows[1]["max_logit_delta"] > 0 and maxima["max_feasible_loss_delta"] > .001
        runtime[mode] = {key: value for key, value in header.items() if key not in {"flags", "mode"}}
        results[mode] = dict(sha256=digest(path), seconds=data["seconds"], first=rows[0], maxima=maxima,
                             rows_verified=len(rows))
    assert runtime["default"] == runtime["deterministic"]
    return dict(job_id=job, elapsed=terminal["elapsed"], logs=logs, runtime=runtime["default"], modes=results)


if __name__ == "__main__":
    parent = OVERNIGHT.parent / "ferranti/f4-c1/checkpoint.npz"
    checkpoint = digest(parent)
    with np.load(parent, allow_pickle=False) as archive:
        ids = archive["audition"].tolist()
        assert len(ids) == len(set(ids)) == 16
        shape = archive["logits"].shape
        assert shape[0] == 128
        assert all(archive[key].shape == shape for key in FIELDS if key != "best")
        assert archive["best"].shape == (128,)
    verified = {
        cluster: verify(cluster, user, job, checkpoint, ids)
        for cluster, user, job in (("ferranti", "gfh527", "528723"), ("leonardo", "sboehler", "65980394"))
    }
    long = OVERNIGHT / "routes/long-leonardo"
    terminal = read(long / "terminal.json")
    assert terminal["job_id"] == "65983766" and terminal["state"] == "TIMEOUT"
    assert terminal["result_sha256"] is None and not (long / "result.json").exists()
    assert digest(long / "checkpoint.npz") == checkpoint
    prior = read(OVERNIGHT / "routes/receipt-recheck.json")["long-leonardo"]
    for member, expected in prior["local_sha256"].items():
        assert digest(long / member) == expected
    print(json.dumps(dict(checkpoint_sha256=checkpoint, fields=FIELDS, shape=shape,
                          audition=ids, reversed_audition=ids[::-1], canonical=list(range(128)),
                          diagnostics=verified, prior_long=terminal), indent=2))

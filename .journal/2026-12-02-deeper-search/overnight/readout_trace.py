"""Verify both trace logs per allocation before comparing repeatability."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).parent
IDS = {"ferranti": "528723", "leonardo": "65980394"}


def load(p):
    data = p.read_bytes()
    return json.loads(data), hashlib.sha256(data).hexdigest()


def read(cluster, job_id):
    root = HERE / cluster
    spec, _ = load(root / "control/spec.json")
    terminal, _ = load(root / "terminal.json")
    aggregate, digest = load(root / "result.json")
    input_row, _ = load(root / "input.json")
    assert terminal["job_id"] == aggregate["job_id"] == job_id
    assert terminal["cluster"] == spec["cluster"] == cluster
    assert terminal["state"] == "COMPLETED" and terminal["exit_code"] == "0:0"
    assert terminal["result_sha256"] == digest
    replay, runtime_fields = {}, []
    for mode in ("default", "deterministic"):
        row, digest = load(root / f"{mode}.json")
        assert digest == aggregate["mode_sha256"][mode]
        assert row["source_sha"] == terminal["source_sha256"] == spec["source_sha256"]
        assert row["input_sha"] == input_row["checkpoint_sha256"]
        assert row["job_id"] == job_id and row["mode"] == mode and row["cluster"] == cluster
        assert [x["step"] for x in row["rows"]] == list(range(50, 83))
        runtime_fields.append(tuple(row[k] for k in ("gpu", "jax", "jaxlib", "topology_seed",
                                                     "optimizer_seed", "candidate_ids")))
        trace = row["rows"]
        replay[mode] = dict(
            seconds=row["seconds"],
            first_gradient_delta=next((x["step"] for x in trace if not x["gradient_equal"]), None),
            first_logit_delta=next((x["step"] for x in trace if x["max_logit_delta"] > 0), None),
            max_relative_gradient_delta=max(x["max_relative_gradient_delta"] for x in trace),
            max_feasible_loss_delta=max(x["max_feasible_loss_delta"] for x in trace),
            max_feasibility_mismatches=max(x["feasible_mismatches"] for x in trace),
            nonfinite_gradients=max(max(x["nonfinite_gradient_counts"]) for x in trace),
        )
        mode_result = replay[mode]
        mode_result["passes"] = (mode_result["max_feasible_loss_delta"] <= .001
                                 and not mode_result["max_feasibility_mismatches"]
                                 and not mode_result["nonfinite_gradients"])
    assert runtime_fields[0] == runtime_fields[1]
    return dict(job_id=job_id, cluster=cluster, modes=replay,
                stabilized=not replay["default"]["passes"] and replay["deterministic"]["passes"])


if __name__ == "__main__":
    print(json.dumps([read(cluster, job) for cluster, job in IDS.items()], indent=2))

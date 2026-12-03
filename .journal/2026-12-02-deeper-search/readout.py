"""Verify retained evidence and apply the preregistered three-case development gate."""

import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
TASKS = (("ferranti", "f4-c1"), ("galvani", "f4-c2"), ("leonardo", "f4-c3"))


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def best(losses, rows):
    return min((losses[i] for i in rows if losses[i] is not None), default=None)


def read_case(cluster, case):
    path = HERE / cluster / case
    submission = read(path / "submission.json")
    terminal = read(path / "terminal.json")
    row = read(path / "result.json")
    assert terminal["state"] == "COMPLETED" and terminal["exit_code"] == "0:0"
    assert terminal["result_sha256"] == sha(path / "result.json")
    for field in ("job_id", "cluster", "source_sha256"):
        assert terminal[field] == submission[field]
    assert row["source_sha"] == terminal["source_sha256"]
    assert row["job_id"] == terminal["job_id"] and row["cluster"] == cluster
    assert row["case"] == read(HERE / "cases.json")[case]
    assert ("H100" if cluster == "ferranti" else "A100") in row["gpu"] and len(row["devices"]) == 1
    assert row["checkpoint_sha256"] == sha(path / "checkpoint.npz")
    assert row["endpoint_sha256"] == sha(path / "endpoint.npz")
    close = all(stage["feasibility_equal"] and stage["max_feasible_difference"] <= 0.001
                for pair in row["parity"].values()
                for key, stage in pair.items() if key != "gradient_equal")
    early, slope = row["audition"], row["slope"]
    assert len(early) == len(set(early)) == len(slope) == len(set(slope)) == 16
    assert early[:12] == slope[:12] and len(row["best300"]) == 128
    loss = row["best300"]
    novel = set(slope) - set(early)
    values = dict(audition=best(loss, early), slope=best(loss, slope),
                  protected=best(loss, early[:12]), nominee=best(loss, novel),
                  all=best(loss, range(128)), new_rows=sorted(novel))
    a, s, p, n, o = (values[key] for key in ("audition", "slope", "protected", "nominee", "all"))
    values["promising"] = close and None not in (a, s, p, n) and min(a, p) - n >= 0.03
    values["headroom"] = close and None not in (a, o) and a - o >= 0.03
    return dict(cluster=cluster, case=case, job_id=row["job_id"], repeat_valid=close, **values)


def main():
    panel = [read_case(*task) for task in TASKS]
    print(json.dumps(dict(cases=panel, advance=sum(row["promising"] for row in panel) >= 2,
                          audit_probes=sum(row["headroom"] for row in panel) >= 2), indent=2))


if __name__ == "__main__":
    main()

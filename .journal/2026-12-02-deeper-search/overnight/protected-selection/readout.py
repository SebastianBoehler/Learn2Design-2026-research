"""Score a frozen shadow shortlist only after the longer repeatability gate."""

import json
from pathlib import Path
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "routes"))
from score_routes import read, sha, verify  # noqa: E402


def main():
    job = HERE.parent / "routes/long-leonardo"
    record = verify(job, "65983766")
    proposal = read(HERE / "f4-c1-slate.json")
    assert record["checkpoint_sha256"] == proposal["checkpoint_sha256"] == sha(job / "checkpoint.npz")
    assert proposal["source_sha256"] == sha(HERE / "shadow.py")
    assert record["seed"] == proposal["topology_seed"]
    assert record["audition"] == proposal["audition"] and record["slope"] == proposal["slope"]
    assert len(record["rows"]) == 128 and proposal["ids"][:12] == proposal["protected"]
    comparisons = dict(repeat=record["repeat"], canonical=record["canonical"])
    valid = all(v["same_feasibility"] and v["max_feasible_delta"] <= .001 for v in comparisons.values())
    result = dict(valid=valid, job_id=record["job_id"], comparisons=comparisons)
    if valid:
        rows = record["rows"]

        def best(ids):
            row = min((i for i in ids if rows[i] is not None), key=lambda i: rows[i]["loss"], default=None)
            if row is None:
                return None
            return dict(row=row, loss=rows[row]["loss"], early_rank=proposal["early_rank"].get(str(row)),
                        design=rows[row]["design"])

        scored = {k: best(proposal[k]) for k in ("protected", "audition", "slope")}
        scored["shadow"] = best(proposal["ids"])
        scored["challengers"] = best(proposal["ids"][12:])
        scored["all"] = best(range(128))
        scored["audition_rejects"] = best(set(range(128)) - set(proposal["audition"]))
        reference = [scored[k] for k in ("protected", "audition", "slope")]
        earned = scored["challengers"] is not None and all(reference)
        gap = (scored["challengers"]["loss"] - min(v["loss"] for v in reference)) if earned else None
        result.update(results=scored, challenger_delta=gap, merits_independent_test=gap is not None and gap <= -.03)
    write_json_durable_no_clobber(HERE / "readout.json", result)
    print(json.dumps({k: (v["loss"] if v is not None else None) for k,v in result.get("results",{}).items()},
                     sort_keys=True))
    print("repeatability", valid, "merits independent test", result.get("merits_independent_test"))


if __name__ == "__main__":
    main()

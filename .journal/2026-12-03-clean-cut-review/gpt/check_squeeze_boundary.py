"""Look up native reflectivity and hard-side power at deep design squeezer attachments."""
import json
from pathlib import Path
from statistics import median

DATA = Path(".journal/day-review-20261011/fused2/data")


def rows(path):
    return [json.loads(l) for l in path.read_text().splitlines() if l.strip()]


def ports(top, x, hard):
    x = dict(zip(top["keys"], x, strict=True))
    out = {}
    for key in x:
        if key.endswith("|'db'") and key.startswith("'boundary"):
            port = key.split("'")[1].removeprefix("boundary")
            mirror = f"m{port}"
            out[port] = dict(R=x[f"'{mirror}'|'reflectivity'"], hard_MW=hard.get(mirror),
                             db=x[key], angle=x[f"'boundary{port}'|'angle'"])
    return out


if __name__ == "__main__":
    top = {r["topology_seed"]:r for r in rows(DATA/"lab"/"atlas"/"topologies.jsonl")}
    st1 = DATA/"st1-20261128"
    diag = {(r["label"],r["case"]):r for r in rows(st1/"diag-finals.jsonl")}
    out = {}
    for r in rows(st1/"finals.jsonl"):
        if r["label"] != "p3":
            continue
        d = diag[r["label"],r["case"]]
        out[r["case"]] = dict(feasible=d["feasible"], loss=d["loss"],
                              attachment=ports(top[r["topology_seed"]],r["best_bounded"],dict(d["hard_MW"])))
    p = min(rows(DATA/"dx1-20261130"/"designs"/"d10-pol-s-best.jsonl"), key=lambda r:r["best"])
    dx1 = dict(row=p["row"], attachment=ports(top[p["topology_seed"]],p["best_bounded"],{}))
    attachments = [v for r in out.values() for v in r["attachment"].values()]
    print(json.dumps({"st1_p3":out, "dx1_c10":dx1, "summary":{"n_total":len(attachments),
          "R_gt_0_999":sum(r["R"]>0.999 for r in attachments),
          "R_median":median(r["R"] for r in attachments),
          "bright_gt_0_1_MW":sum(r["hard_MW"] is not None for r in attachments)}}, indent=2))

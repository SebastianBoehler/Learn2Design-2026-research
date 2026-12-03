"""Choose exact archived starts from the original and one physically distinct route."""

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).parent.resolve()
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "lab/dx1"))
from template import templates  # noqa: E402


for case in ("c2", "c8", "c9"):
    diagnostic = json.loads((HERE.parents[1] / f"dx1-response-{case}.json").read_bytes())
    raw = Path(diagnostic["source"]).read_bytes()
    if hashlib.sha256(raw).hexdigest() != diagnostic["source_sha256"]:
        raise ValueError(f"{case}: source hash mismatch")
    rows = list(enumerate(map(json.loads, raw.splitlines())))
    original = rows[diagnostic["source_row"]][1]["template"]
    possible = templates(diagnostic["topology"])
    t = possible[original]
    eligible = [(i, r) for i, r in rows if possible[r["template"]]["center"] != t["center"]
                and possible[r["template"]]["laser"] != t["laser"]]
    alternate = min(eligible, key=lambda a: (a[1]["best"], a[1]["template"]))[1]["template"]
    arms = {}
    for arm, k in (("original", original), ("alternate", alternate)):
        group = [dict(index=i, vector=r["best_bounded"], start_loss=r["best"])
                 for i, r in rows if r["template"] == k]
        assert len(group) == 6 and len({len(v["vector"]) for v in group}) == 1
        arms[arm] = dict(template_id=k, route=possible[k], rows=group)
    out = dict(case=case, topology=diagnostic["topology"], topology_seed=diagnostic["topology_seed"],
               source_sha256=diagnostic["source_sha256"], arms=arms)
    with (HERE / f"{case}.json").open("x") as f:
        json.dump(out, f, sort_keys=True)
    print(case, original, alternate, t["center"], possible[alternate]["center"],
          t["laser"], possible[alternate]["laser"])

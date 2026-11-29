"""HX4 deviation v3: ST1's power diagnostics for every lib-v5 donor, on the donor's own topology (CPU reference
simulator, lab/st1/diagnose.py), as a table keyed by "<topology>|<loss:.6f>" that the v3 frame embeds (the evaluator's
library loader keeps only topology/kv/loss/prior, so the table travels inside the candidate module).

    .venv/bin/python lab/hx4/donor_diag.py run [NPROC]   # writes data/hx4-20261128/lib-v5-diag.jsonl (resumable)
    .venv/bin/python lab/hx4/donor_diag.py build         # writes data/hx4-20261128/donor-diag-table.json
Only unrotated entries (no "rotation" or rotation 0) are simulated; a quarter turn of a design has the same power
structure, so rotated entries inherit the diagnostics of the unrotated entry with the same source and topology seed.
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
F2 = ROOT / ".journal/day-review-20261011/fused2"
LIB5 = F2 / "data/assets/lib-v5.json"
TABLE = F2 / "data/hx4-20261128/donor-diag-table.json"
COLS = ("feasible", "n_hard_at_limit", "max_hard_MW", "n_gt_1MW", "n_soft_at_limit", "legs_gt3MW", "legs_gt1MW",
        "series3", "lock_frac")
OUT = F2 / "data/hx4-20261128/lib-v5-diag.jsonl"
FIELDS = ("loss", "feasible", "max_hard_MW", "n_hard_at_limit", "n_gt_1MW", "n_soft_at_limit", "legs_gt3MW",
          "legs_gt1MW", "series3", "lock_frac", "hard_MW", "top_legs", "top_leg_MW")


def ident(e):
    return f"{e['source']}|{e['topology_seed']}"


def one(e):
    import contextlib
    sys.path.insert(0, str(ROOT / "lab/st1"))
    sys.path.append(str(F2))
    import jax
    jax.config.update("jax_enable_x64", True)
    from dfbench.problems import UIFOProblem
    from pf0_power_census import tracer as make_tracer
    from s2ft_base import pair_key
    from diagnose import diagnose
    with contextlib.redirect_stdout(sys.stderr):
        p = UIFOProblem(size=3, topology_seed=int(e["topology_seed"]))
    if p.topology_string != e["topology"]:
        return dict(id=ident(e), error="topology mismatch")
    keys = [pair_key(q) for q in p.optimization_pairs]
    missing = [k for k in keys if k not in e["kv"]]
    if missing:
        return dict(id=ident(e), error=f"{len(missing)} keys missing")
    d = diagnose(p, make_tracer(p), keys, [e["kv"][k] for k in keys])
    return dict(id=ident(e), **{k: d[k] for k in FIELDS})


def run(nproc=8):
    entries = [e for e in json.loads(LIB5.read_text())["entries"] if e.get("rotation", 0) == 0]
    done = {json.loads(l)["id"] for l in OUT.read_text().splitlines()} if OUT.exists() else set()
    todo = [e for e in entries if ident(e) not in done]
    print(f"{len(entries)} base entries, {len(todo)} to do", flush=True)
    with ProcessPoolExecutor(nproc) as ex, open(OUT, "a") as fh:
        for r in ex.map(one, todo, chunksize=2):
            fh.write(json.dumps(r) + "\n")
            fh.flush()


def build():
    diag = {}
    for l in OUT.read_text().splitlines():
        r = json.loads(l)
        if "error" not in r:
            diag[r.pop("id")] = r
    table = {}
    for e in json.loads(LIB5.read_text())["entries"]:
        d = diag.get(ident(e))
        if d is not None:
            row = [d[c] for c in COLS]
            row[0], row[2], row[-1] = int(row[0]), round(row[2], 4), round(row[-1] or 0.0, 3)
            table[f"{e['topology']}|{float(e['loss']):.6f}"] = row
    TABLE.write_text(json.dumps(dict(columns=COLS, rows=table)))
    print(f"table: {len(table)} keys from {len(diag)} base diagnostics")


if __name__ == "__main__":
    {"run": lambda: run(int(sys.argv[2]) if len(sys.argv) > 2 else 8), "build": build}[sys.argv[1]]()

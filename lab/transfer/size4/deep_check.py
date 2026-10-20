"""Size-4 parity at deep designs: dataset.h5's best size-4 setups (topology strings, stored
bounded parameters) through differometor-fast's harness (fast root, dense) vs plain differometor
and the refined reference, on several frequency grids.

    ~/Documents/GitHub/differometor-fast/.venv/bin/python lab/transfer/size4/deep_check.py \
        --top 3 --grids dfbench:broadband gravitune:supernova gravitune:29_166 \
        --designs run_data/size4/deep_designs.json --out run_data/size4/parity_deep.jsonl
    .venv/bin/python lab/transfer/size4/deep_check.py --top 3 --export run_data/size4/deep_designs.json
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import warnings
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, os.path.join(os.path.expanduser("~/Documents/GitHub/differometor-fast"), "scripts"))


def dataset_designs(size, top):
    import h5py
    ds = h5py.File(REPO / "dataset" / "dataset.h5", "r")
    en = ds["entries"][:]
    idx = [i for i in np.argsort(en["loss"]) if en["size"][i] == size][:top]
    for i in idx:
        e = en[i]
        p = np.asarray(ds["bounded_params"][e["param_offset"]: e["param_offset"] + e["param_length"]], float)
        yield dict(index=int(i), topology=e["topology_string"].decode(), stored=float(e["loss"]), x=p)


def export(size, top, path):
    """Write the designs as JSON (run with a venv that has h5py; the fast venv does not)."""
    rows = [dict(d, x=d["x"].tolist()) for d in dataset_designs(size, top)]
    Path(path).write_text(json.dumps(rows))


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=4)
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--grids", nargs="+", default=["dfbench:broadband"])
    ap.add_argument("--impls", nargs="+", default=["ref", "refin", "fast", "dense"])
    ap.add_argument("--designs", default=None, help="JSON from --export (else read dataset.h5)")
    ap.add_argument("--export", default=None, help="write the designs to this JSON and exit")
    ap.add_argument("--out", default=None)
    a = ap.parse_args(argv)
    if a.export:
        return export(a.size, a.top, a.export)
    import jax
    import jax.numpy as jnp
    import differometor_fast as dff
    import parity as P
    from differometor_fast.health import pivot_health

    warnings.filterwarnings("ignore", message="differometor_fast is verified")
    designs = (dataset_designs(a.size, a.top) if a.designs is None else
               [dict(d, x=np.asarray(d["x"], float)) for d in json.loads(Path(a.designs).read_text())])
    for d in designs:
        for grid in a.grids:
            prob = dff.make_uifo_problem(grid, size=a.size, topology=d["topology"])
            if prob.n_params != len(d["x"]):
                row = dict(index=d["index"], grid=grid, error=f"n_params {prob.n_params} != stored {len(d['x'])}")
            else:
                x = jnp.asarray(d["x"])
                fns = P.x_functions(prob, a.impls)
                out = {k: jax.device_get(f(x)) for k, f in fns.items()}
                lo, hi = (np.asarray(v) for v in prob.bounds)
                s = np.clip((d["x"] - lo) / (hi - lo), 1e-300, 1 - 1e-16)
                h = jax.device_get(jax.jit(pivot_health(prob))(jnp.asarray(np.log(s) - np.log1p(-s))))
                row = dict(index=d["index"], topology=d["topology"], grid=grid, stored=d["stored"],
                           n_params=prob.n_params, loss_ref=float(out["ref"][0][0]),
                           loss_refin=float(out["refin"][0][0]),
                           feasible_refin=bool(out["refin"][0][1]["is_feasible"]),
                           **{f"pivot.{k}": [float(v[0]), float(v[1])] for k, v in h.items()})
                jac = P.dxdz(x, prob.bounds)
                for name in out:
                    if name != "refin":
                        row.update({f"{name}_vs_refin.{m}": v for m, v in
                                    P.compare(out[name], out["refin"], jac).items()})
            with open(a.out, "a") as fh:
                fh.write(json.dumps(row) + "\n")
            print(json.dumps({k: row.get(k) for k in ("index", "grid", "stored", "loss_refin", "error",
                                                      "fast_vs_refin.loss_rel", "fast_vs_refin.grad_rel",
                                                      "ref_vs_refin.loss_rel")}), flush=True)


if __name__ == "__main__":
    main()

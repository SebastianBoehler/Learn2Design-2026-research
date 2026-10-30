#!/usr/bin/env python3
"""Re-score GraviTune-Dataset broadband 3x3 UIFO runs with the competition objective.

Usage (repo .venv python; downloads live outside the repo):
  scan:    gravitune_rescore.py scan --examples DIR --files DIR --out scan.json
  map:     gravitune_rescore.py map --examples DIR --files DIR --scan scan.json --top 200 --out mapped.json
  rescore: gravitune_rescore.py rescore --mapped mapped.json --shard 0/4 --out gt_shard0.json
  simplified: gravitune_rescore.py simplified --examples DIR --files DIR --runs runs.json --shard 0/3 --out s0.json
  corpus:  gravitune_rescore.py corpus --top 100 --shard 0/4 --out ds_shard0.json
  bands:   tools/gravitune_bands.py (all GraviTune bands; Scorer/evaluate_graph take band=...)

Mapping (verified against dataset/dataset.h5 on shared source_file/run_id):
  topology string: interior cell = (component, edge source ports); boundary cell = node names;
  bounded vector:  lo + (hi - lo) * sigmoid(best_parameters), angle bound [0, 360]
                   (matches dataset.h5 bounded_params to 1.5e-9).
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]


def _gt_imports(examples):
    sys.path.insert(0, examples)
    import h5_json
    import summarize_dataset

    return h5_json, summarize_dataset


def scan(args):
    import h5py

    h5j, sd = _gt_imports(args.examples)
    runs, files = [], {}
    for p in sorted(glob.glob(f"{args.files}/*.h5")):
        with h5py.File(p, "r") as h:
            e = h5j.read_h5_json(h["experiment_data"])
            fr = e.get("frequency_ranges") or [e.get("frequency_range")]
            name = os.path.basename(p)
            files[name] = [fr, e.get("uifo_size")]
            if fr != ["broadband"] or e.get("uifo_size") != 3:
                continue
            for rid, run in h["runs"].items():
                if sd.run_ranges(run) != frozenset({"broadband"}):
                    continue
                loss = h5j.scalar_float(run, "loss_senspow")
                if loss is None:
                    continue
                runs.append(
                    dict(
                        file=name,
                        run=rid,
                        loss=loss,
                        loss_incoherent=h5j.scalar_float(run, "loss_incoherent_senspow"),
                        loss_optimized=h5j.scalar_float(run, "loss_optimized"),
                        complexity=h5j.scalar_float(run, "complexity"),
                        reoptimized=bool(e.get("initialized_from")),
                        nf=e.get("number_of_frequencies"),
                        qamplfreq=e.get("qamplfreq"),
                        loss_mode=e.get("loss_mode"),
                        noise_model=e.get("noise_model"),
                    )
                )
    Path(args.out).write_text(json.dumps(dict(runs=runs, files=files)))
    print(len(files), "files scanned;", len(runs), "broadband 3x3 runs")


# ---- graph -> topology string ------------------------------------------------
def _center_sig(g, rc):
    return (
        g["nodes"][f"center{rc}"]["component"],
        tuple(g["edges"][f"center{rc}_m{m}{rc}"]["source_port"] for m in "lrtb"),
    )


def _bnd_sig(g, pos):
    nd = g["nodes"]
    if f"boundary{pos}lo" in nd:
        return "H"
    if f"boundary{pos}detector" in nd:
        return "detector"
    return nd[f"boundary{pos}"]["component"]


def _tables():
    from differometor.setups import uifo
    from dfbench.problems.uifo.uifo_problem import _CENTER_TO_CHAR, topology_from_string

    def graph(t):
        c, b = topology_from_string(t, 3)
        d = uifo(size=3, mode="space_modulation", random=True, centers=c, boundaries=b)[0].to_data()
        return json.loads(d) if isinstance(d, str) else d

    ct = {_center_sig(graph(ch * 9 + "-SSLLLLLLLLLL"), "11"): ch for ch in _CENTER_TO_CHAR.values()}
    bt = {"laser": "L", "squeezer": "S", "detector": "D", "H": "H"}  # probing via a readout-less graph is random
    return ct, bt


def to_topology(g, ct, bt):
    from dfbench.problems.uifo.uifo_problem import _boundary_positions, _interior_positions

    return (
        "".join(ct[_center_sig(g, p)] for p in _interior_positions(3))
        + "-"
        + "".join(bt[_bnd_sig(g, p)] for p in _boundary_positions(3))
    )


# ---- scoring ------------------------------------------------------------------
def make_problem(topology, band=None):
    """Competition UIFOProblem (band None/'broadband') or the differometor_fast GraviTune band grid."""
    if band in (None, "broadband"):
        from dfbench.problems import UIFOProblem

        return UIFOProblem(size=3, topology=topology, n_frequencies=50)
    from differometor_fast.grids import make_uifo_problem
    from differometor_fast.uifo import resolve_grid

    return make_uifo_problem(resolve_grid(band), size=3, topology=topology)


class Scorer:
    def __init__(self, band=None):
        self.cache, self.band = {}, band

    def score(self, topology, params):
        import jax.numpy as jnp

        if topology not in self.cache:
            self.cache.clear()
            prob = make_problem(topology, self.band)
            self.cache[topology] = (prob, prob.objective_function_aux)
        prob, f = self.cache[topology]
        if len(params) != prob.n_params:
            return dict(error=f"n_params {len(params)} != {prob.n_params}")
        loss, aux = f(jnp.asarray(params))
        return dict(rescored=float(loss), feasible=bool(aux["is_feasible"]))


def map_runs(args):
    """Walk runs by stored loss; keep the first --top that map onto a full 3x3 UIFOProblem."""
    import h5py

    h5j, _ = _gt_imports(args.examples)
    ct, bt = _tables()
    from dfbench.problems import UIFOProblem

    cands = sorted(json.loads(Path(args.scan).read_text())["runs"], key=lambda r: r["loss"])
    kept, skipped, probs = [], {"unmappable_graph": 0, "n_params_mismatch": 0}, {}
    for r in cands:
        if len(kept) >= args.top:
            break
        with h5py.File(f"{args.files}/{r['file']}", "r") as h:
            run = h["runs"][r["run"]]
            g = h5j.read_h5_json(run["setup_graph"])
            g = json.loads(g) if isinstance(g, str) else g
            raw = np.asarray(h5j.read_h5_json(run["best_parameters"]), dtype=float).ravel()
        try:
            t = to_topology(g, ct, bt)
        except KeyError:
            skipped["unmappable_graph"] += 1
            continue
        if t not in probs:
            prob = UIFOProblem(size=3, topology=t, n_frequencies=50)
            names = [prob._property_name_from_optimization_pair(p) for p in prob._optimization_pairs]
            probs[t] = (
                np.array([0.0 if n == "angle" else prob.bounds[0][k] for k, n in enumerate(names)]),
                np.array([360.0 if n == "angle" else prob.bounds[1][k] for k, n in enumerate(names)]),
            )
        lo, hi = probs[t]
        if len(raw) != len(lo):
            skipped["n_params_mismatch"] += 1
            continue
        kept.append(dict(rank=len(kept) + 1, topology=t, **r, bounded=(lo + (hi - lo) / (1 + np.exp(-raw))).tolist()))
    Path(args.out).write_text(json.dumps(dict(kept=kept, skipped=skipped, walked=len(kept) + sum(skipped.values()))))
    print(len(kept), "kept; skipped", skipped, "(these were ranked above the cutoff)")


def rescore(args):
    kept = json.loads(Path(args.mapped).read_text())["kept"]
    k, n = map(int, args.shard.split("/"))
    sc, out = Scorer(), []
    for r in kept[k::n]:
        res = sc.score(r["topology"], r.pop("bounded"))
        out.append(dict(**r, **res))
        print(r["rank"], r["loss"], res, flush=True)
        Path(args.out).write_text(json.dumps(out))


# ---- simplified graphs: evaluate the stored graph directly
OPT = ["reflectivity", "tuning", "db", "angle", "power", "mass", "length"]
TEMPLATE = "BADFEDFEE-SSLLLLLSHSSL"  # host problem: only its loss/penalty/reference are used


def _mode_graph(q, mode, full):
    """Amplitude/frequency-modulation setup for a (possibly simplified) q-mode graph:
    the q graph without its signal nodes, plus one modulation signal per surviving laser
    (cloned from the template's signal of that mode, retargeted)."""
    import copy

    nodes = {k: copy.deepcopy(v) for k, v in q["nodes"].items() if v["component"] != "signal"}
    proto = next(
        v for v in full[mode]["nodes"].values() if v["component"] == "signal" and v["target"].startswith("boundary")
    )
    for k in [k for k, v in nodes.items() if v["component"] == "laser"]:
        sig = copy.deepcopy(proto)
        sig["target"] = k
        if isinstance(sig["properties"]["amplitude"], tuple):
            sig["properties"]["amplitude"] = (f"{k}_power", sig["properties"]["amplitude"][1])
        nodes["s" + k] = sig
    return dict(parameters=q["parameters"], nodes=nodes, edges=copy.deepcopy(q["edges"]))


def evaluate_graph(q, raw, bounds, jitter=(), band=None):
    """Competition objective (UIFOProblem loss/penalty/feasibility) on an arbitrary stored graph."""
    import jax.numpy as jnp
    from differometor.setups import Setup, constrain_inter_grid_cell_spaces, uifo
    from differometor.simulate import run_build_step
    from dfbench.problems.uifo.uifo_problem import topology_from_string

    c, b = topology_from_string(TEMPLATE, 3)
    full = {
        m: uifo(size=3, mode=m, random=True, centers=c, boundaries=b)[0].to_data()
        for m in ("amplitude_modulation", "frequency_modulation")
    }
    pairs = constrain_inter_grid_cell_spaces(q["parameters"], OPT)
    if len(pairs) != len(raw):
        return dict(error=f"pairs {len(pairs)} != params {len(raw)}")
    host = make_problem(TEMPLATE, band)  # fresh per graph: a reused host leaks state (vac 0.5498 vs 0.5466)
    host._optimization_pairs = pairs
    graphs = dict(q=q, a=_mode_graph(q, "amplitude_modulation", full), f=_mode_graph(q, "frequency_modulation", full))
    for key, g in graphs.items():
        arrays, *meta = run_build_step(Setup.from_data(g), [("f", "frequency")], host._frequencies, pairs)
        setattr(host, {"q": "_q", "a": "_ampl", "f": "_freq"}[key] + "_arrays", arrays)
        setattr(host, {"q": "_q", "a": "_ampl", "f": "_freq"}[key] + "_metadata", meta)
    host._homodyne = any(v["component"] == "qhd" for v in q["nodes"].values())
    host._build_objective_function()
    name = lambda p: (p[0] if isinstance(p[0], list) else p)[1]
    lo = np.array([bounds[name(p)][0] for p in pairs])
    hi = np.array([bounds[name(p)][1] for p in pairs])
    vec = lo + (hi - lo) / (1 + np.exp(-raw))
    loss, aux = host.objective_function_aux(jnp.asarray(vec))
    out = dict(
        rescored=float(loss),
        feasible=bool(aux["is_feasible"]),
        n_params=len(raw),
        sens_loss=float(aux["sensitivity_loss"]),
        penalty=float(aux["penalty"]),
    )
    if jitter:  # conditioning probe: relative parameter noise, 3 draws per scale
        rng = np.random.default_rng(0)
        out["jitter"] = {
            str(sc): [
                float(host.objective_function(jnp.asarray(vec * (1 + sc * rng.standard_normal(vec.size)))))
                for _ in range(3)
            ]
            for sc in jitter
        }
    return out


def simplified(args):
    """Evaluate runs listed in --runs (json list of {file, run, loss}) with evaluate_graph."""
    import h5py

    h5j, _ = _gt_imports(args.examples)
    items = json.loads(Path(args.runs).read_text())
    k, n = map(int, args.shard.split("/"))
    out = []
    for i, r in list(enumerate(items))[k::n]:
        with h5py.File(f"{args.files}/{r['file']}", "r") as h:
            run = h["runs"][r["run"]]
            q = h5j.read_h5_json(run["setup_graph"])
            q = json.loads(q) if isinstance(q, str) else q
            raw = np.asarray(h5j.read_h5_json(run["best_parameters"]), dtype=float).ravel()
            bounds = h5j.read_h5_json(h["experiment_data"])["parameter_type_bounds"]
        try:
            res = evaluate_graph(q, raw, bounds, jitter=(1e-9, 1e-7) if args.jitter else ())
        except Exception as ex:  # keep going; record the failure
            res = dict(error=repr(ex)[:200])
        out.append(dict(idx=i, **r, **res))
        print(i, r["loss"], res, flush=True)
        Path(args.out).write_text(json.dumps(out))


def corpus(args):
    import h5py

    ds = h5py.File(REPO / "dataset/dataset.h5", "r")
    en = ds["entries"][:]
    order = np.argsort(en["loss"])[: args.top]
    sc, out = Scorer(), []
    for rank, i in enumerate(order, 1):
        if (rank - 1) % int(args.shard.split("/")[1]) != int(args.shard.split("/")[0]):
            continue
        e = en[i]
        p = ds["bounded_params"][e["param_offset"] : e["param_offset"] + e["param_length"]]
        t = e["topology_string"].decode()
        res = sc.score(t, p)
        out.append(
            dict(
                rank=rank,
                index=int(i),
                topology=t,
                size=int(e["size"]),
                stored=float(e["loss"]),
                source_file=e["source_file"].decode(),
                run_id=e["run_id"].decode(),
                reoptimized=bool(e["initialized_from"]),
                **res,
            )
        )
        print(rank, e["loss"], res, flush=True)
        Path(args.out).write_text(json.dumps(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (
        ("scan", scan),
        ("map", map_runs),
        ("rescore", rescore),
        ("simplified", simplified),
        ("corpus", corpus),
    ):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        s.add_argument("--out", required=True)
        for flag, cmds in (
            ("--examples", "scan map simplified"),
            ("--files", "scan map simplified"),
            ("--scan", "map"),
            ("--mapped", "rescore"),
        ):
            if name in cmds.split():
                s.add_argument(flag, required=True)
        if name == "simplified":
            s.add_argument("--runs", required=True)
            s.add_argument(
                "--jitter", action="store_true", help="also probe loss sensitivity to 1e-9/1e-7 relative noise"
            )
        if name in ("rescore", "simplified", "corpus", "map"):
            s.add_argument("--top", type=int, default=100)
            s.add_argument("--shard", default="0/1")
    args = ap.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()

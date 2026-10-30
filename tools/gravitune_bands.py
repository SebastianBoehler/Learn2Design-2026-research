#!/usr/bin/env python3
"""GraviTune-Dataset 3x3 UIFO runs re-scored per frequency band on our band objective.

  index:   gravitune_bands.py index                              -> gravitune_cache/out/index.json
  score:   gravitune_bands.py score --band supernova --top 50    -> gravitune_cache/out/<band>.jsonl
  summary: gravitune_bands.py summary                            -> docs/research/data/2026-10-20-gravitune-bands-rescore.json

Files: tools/gravitune_fetch.py (pinned commit, blob-SHA verified). A band's runs are all 3x3 runs that cover
it: single-band experiments and joint multi-band ones (one parameter row per band; the joint loss_senspow is
the mean of the per-band losses). Per-band stored loss = mean log10(sensitivities_<band> / Voyager target).
Objective: gravitune_rescore.make_problem(topology, band): dfbench UIFOProblem (competition grid) for
broadband, else differometor_fast GridUIFOProblem on resolve_grid(band); plain differometor, float64.
Full-grid runs (graph maps onto the 3x3 template): topology string + bounded vector. Simplified (pruned)
runs and inter_cell_equal-coupled runs: stored graph evaluated directly (evaluate_graph); pruned ones stock
and with vacuum at open directional-beamsplitter ports (gravitune_vacuum.py; 2026-10-19-pruning-study.md).
Walks each band's runs by stored loss until --top of each kind are scored; resumable.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
CACHE, OUTD = HERE / "gravitune_cache", HERE / "gravitune_cache" / "out"
FUSED2 = REPO / ".journal/day-review-20261011/fused2"
DFF = Path(os.environ.get("DIFFEROMETOR_FAST", Path.home() / "Documents/GitHub/differometor-fast")) / "src"
sys.path[:0] = [str(HERE), str(FUSED2), str(DFF)]
sys.path.append(str(CACHE / "examples"))  # upstream h5_json / summarize_dataset (json, zlib, h5py, numpy only)


def bands():
    from differometor_fast.grids import grid_ids

    return [g.split(":", 1)[1] for g in grid_ids() if g.startswith("gravitune:")]


def _gt():
    import h5_json
    import summarize_dataset

    return h5_json, summarize_dataset


def targets():
    """Voyager target sensitivity per band on our band objective (cached in out/targets.json)."""
    t = OUTD / "targets.json"
    if not t.exists():
        import jax

        jax.config.update("jax_enable_x64", True)
        import gravitune_rescore as gr

        OUTD.mkdir(parents=True, exist_ok=True)
        t.write_text(
            json.dumps(
                {
                    b: np.asarray(gr.make_problem(gr.TEMPLATE, b)._target_sensitivities, float).ravel().tolist()
                    for b in bands()
                }
            )
        )
    return {b: np.asarray(v) for b, v in json.loads(t.read_text()).items()}


def index(a):
    import h5py

    h5j, sd = _gt()
    tg = targets()
    expected = [
        x["path"][6:]
        for x in json.loads((CACHE / "tree.json").read_text())["tree"]
        if x["path"].startswith("files/") and x["path"].endswith(".h5")
    ]
    files, runs, missing = {}, [], []
    for name in expected:
        p = CACHE / "files" / name
        if not p.exists():
            missing.append(name)
            continue
        with h5py.File(p, "r") as h:
            e = h5j.read_h5_json(h["experiment_data"])
            files[name] = dict(
                ranges=e.get("frequency_ranges") or [e.get("frequency_range")],
                size=e.get("uifo_size"),
                n_runs=len(h["runs"]),
                init=bool(e.get("initialized_from")),
                coupling=e.get("uifo_length_coupling"),
                nf=e.get("number_of_frequencies"),
                qamplfreq=e.get("qamplfreq"),
                loss_mode=e.get("loss_mode"),
                noise_model=e.get("noise_model"),
            )
            if e.get("uifo_size") != 3:
                continue
            for rid, run in h["runs"].items():
                rr = sorted(sd.run_ranges(run))
                # per-band stored loss = mean log10(sens/target) on that band; joint loss_senspow = mean over bands
                bl = {
                    b: float(np.mean(np.log10(np.asarray(run[f"sensitivities_{b}"], float).ravel() / tg[b])))
                    for b in rr
                    if f"sensitivities_{b}" in run and b in tg
                }
                runs.append(
                    dict(
                        file=name,
                        run=rid,
                        ranges=rr,
                        band_loss=bl,
                        loss=h5j.scalar_float(run, "loss_senspow"),
                        complexity=h5j.scalar_float(run, "complexity"),
                    )
                )
    OUTD.mkdir(parents=True, exist_ok=True)
    (OUTD / "index.json").write_text(
        json.dumps(dict(n_expected=len(expected), missing=missing, files=files, runs=runs))
    )
    print(len(files), "of", len(expected), "files indexed;", len(runs), "3x3 runs;", len(missing), "missing")


def band_runs(idx, band, single=False):
    """3x3 runs covering band, ranked by per-band stored loss; single=True: file and run ranges exactly [band]."""
    f = idx["files"]
    rs = [
        dict(r, band_stored=r["band_loss"][band])
        for r in idx["runs"]
        if band in r["band_loss"]
        and np.isfinite(r["band_loss"][band])
        and (not single or (r["ranges"] == [band] and f[r["file"]]["ranges"] == [band]))
    ]
    return sorted(rs, key=lambda r: r["band_stored"])


def cache_voyager_reference():
    """UIFOProblem.__init__ re-simulates the Voyager reference (85 % of a build) for every topology; it depends
    only on the frequency grid, so reuse it per grid. Same computation, bit-identical targets."""
    import dfbench.problems.uifo.uifo_problem as up

    if getattr(up.run_setups, "_cached", False):
        return
    orig, memo = up.run_setups, {}

    def run_setups(setups, frequencies, *args, **kwargs):
        key = np.asarray(frequencies).tobytes()
        if args or kwargs or len(setups) != 3:
            return orig(setups, frequencies, *args, **kwargs)
        if key not in memo:
            memo[key] = orig(setups, frequencies)
        return memo[key]

    run_setups._cached = True
    up.run_setups = run_setups


def _try(f):
    try:
        return f()
    except KeyError:
        return None


def _full_vector(prob, raw):
    names = [prob._property_name_from_optimization_pair(p) for p in prob._optimization_pairs]
    lo = np.array([0.0 if n == "angle" else prob.bounds[0][k] for k, n in enumerate(names)])
    hi = np.array([360.0 if n == "angle" else prob.bounds[1][k] for k, n in enumerate(names)])
    return lo + (hi - lo) / (1 + np.exp(-raw))


def score(a):
    import h5py
    import jax

    jax.config.update("jax_enable_x64", True)
    import jax.numpy as jnp
    import gravitune_rescore as gr
    import gravitune_vacuum as vacfix  # fused2/vacfix.py without its unshared LINKING_FUNCTIONS bug

    cache_voyager_reference()
    h5j, _ = _gt()
    idx = json.loads((OUTD / "index.json").read_text())
    out = OUTD / f"{a.band}.jsonl"
    done = [json.loads(line) for line in out.open()] if out.exists() else []
    seen = {(r["file"], r["run"]) for r in done}
    count = {k: sum(r["kind"] == k for r in done) for k in ("full", "simplified")}
    lim = dict(full=a.top, simplified=a.top_simplified or a.top)
    k_sh, n_sh = map(int, a.shard.split("/"))
    ct, bt = gr._tables()
    prob_cache = {}
    for rank, r in enumerate(band_runs(idx, a.band), 1):
        if all(count[k] >= lim[k] for k in lim) or (a.max_stored is not None and r["band_stored"] >= a.max_stored):
            break
        if rank % n_sh != k_sh:
            continue
        if (r["file"], r["run"]) in seen:
            continue
        meta = idx["files"][r["file"]]
        if meta["coupling"] == "fractional_path_total":  # parameter layout not recoverable (Oct 19 re-score)
            continue
        with h5py.File(CACHE / "files" / r["file"], "r") as h:
            run = h["runs"][r["run"]]
            q = h5j.read_h5_json(run["setup_graph"])
            q = json.loads(q) if isinstance(q, str) else q
            raw = np.asarray(h5j.read_h5_json(run["best_parameters"]), dtype=float)
            bounds = h5j.read_h5_json(h["experiment_data"])["parameter_type_bounds"]
        if raw.ndim == 2:  # multi-band experiments: one parameter row per band, in frequency_ranges order
            raw = raw[meta["ranges"].index(a.band)]
        raw = raw.ravel()
        row = dict(
            rank=rank,
            file=r["file"],
            run=r["run"],
            stored=r["band_stored"],
            joint_stored=r["loss"],
            ranges=meta["ranges"],
            single=meta["ranges"] == [a.band],
            complexity=r["complexity"],
            n_params=len(raw),
            init=meta["init"],
            coupling=meta["coupling"],
            nf=meta["nf"],
        )
        t = _try(lambda: gr.to_topology(q, ct, bt))
        kind = "simplified" if t is None else "full"
        if count[kind] >= lim[kind]:
            continue
        if t is not None and t not in prob_cache:
            prob_cache.clear()
            prob_cache[t] = gr.make_problem(t, a.band)
        if t is not None and len(raw) != prob_cache[t].n_params:  # template graph, other layout: score directly
            kind = "simplified"
        # inter_cell_equal graphs carry fixed values the competition template does not: evaluate the graph itself
        graph = kind == "simplified" or meta["coupling"] == "inter_cell_equal"
        row.update(kind=kind, topology=t, evaluator="graph" if graph else "template")
        try:
            if not graph:
                loss, aux = prob_cache[t].objective_function_aux(jnp.asarray(_full_vector(prob_cache[t], raw)))
                row.update(rescored=float(loss), feasible=bool(aux["is_feasible"]))
            else:
                row["n_dbs"] = sum(v["component"] == "directional_beamsplitter" for v in q["nodes"].values())
                vacfix.disable()
                s = gr.evaluate_graph(q, raw, bounds, band=a.band)
                row.update(rescored=s.get("rescored"), feasible=s.get("feasible"), error=s.get("error"))
                if kind == "simplified":  # open circulator ports need vacuum (pruning study)
                    vacfix.enable()
                    v = gr.evaluate_graph(q, raw, bounds, band=a.band)
                    vacfix.disable()
                    row.update(
                        vac=v.get("rescored"), vac_feasible=v.get("feasible"), error=s.get("error") or v.get("error")
                    )
        except Exception as ex:  # record and continue
            row["error"] = repr(ex)[:200]
        count[kind] += 1
        print(json.dumps(row), flush=True)
        with out.open("a") as fh:
            fh.write(json.dumps(row) + "\n")
    print(a.band, "done", count, flush=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    from gravitune_bands_report import summary

    for name, fn in (("index", index), ("score", score), ("summary", summary)):
        s = sub.add_parser(name)
        s.set_defaults(fn=fn)
        if name == "score":
            s.add_argument("--band", required=True)
            s.add_argument("--top", type=int, default=50)
            s.add_argument("--top-simplified", type=int, help="simplified runs to score (default: --top)")
            s.add_argument(
                "--max-stored", type=float, help="stop at runs whose stored loss is >= this (vac >= stock bound)"
            )
            s.add_argument("--shard", default="0/1", help="k/n: score runs with rank %% n == k (appends to one file)")
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()

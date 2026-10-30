"""Dump GraviTune simplified (pruned) designs for the Finesse cross-check (runs in .venv).

These graphs have open circulator ports, where stock differometor 0.0.5 injects no vacuum
(docs/research/2026-10-19-pruning-study.md).  Finesse injects vacuum at every open port, so its
loss should land on the vacuum-corrected value, not on the stock one.

    .venv/bin/python -m lab.finesse_check.gravitune_ref --idx 0 3 6 \
        --runs "$NOTES/gravitune-rescore/simp_list.json"
"""

import argparse
import copy
import json
import sys
from pathlib import Path

import jax

jax.config.update("jax_enable_x64", True)
import h5py  # noqa: E402
import numpy as np  # noqa: E402

from lab.finesse_check.reference import serialize, simulate_setups  # noqa: E402

GT = Path("tools/gravitune_cache")
VAC = Path(".journal/day-review-20261011/fused2/prune/gt_vacuum_rescore.jsonl")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--idx", nargs="+", type=int, required=True)
    ap.add_argument("--runs", required=True)
    ap.add_argument("--out", default="lab/finesse_check/out/ref")
    a = ap.parse_args()
    sys.path.insert(0, str(GT / "examples"))
    sys.path.insert(0, "tools")
    import h5_json as h5j
    import gravitune_rescore as gr
    from differometor.setups import Setup, constrain_inter_grid_cell_spaces, uifo
    from differometor.utils import set_value
    from dfbench.problems.uifo.uifo_problem import topology_from_string, UIFOProblem

    items = json.load(open(a.runs))
    vac = {r["idx"]: r for r in map(json.loads, open(VAC))}
    host = UIFOProblem(size=3, topology=gr.TEMPLATE)
    freqs, target = host._frequencies, np.asarray(host._target_sensitivities).ravel()
    c, b = topology_from_string(gr.TEMPLATE, 3)
    full = {
        m: uifo(size=3, mode=m, random=True, centers=c, boundaries=b)[0].to_data()
        for m in ("amplitude_modulation", "frequency_modulation")
    }
    for i in a.idx:
        r = items[i]
        with h5py.File(GT / "files" / r["file"]) as h:
            run = h["runs"][r["run"]]
            q = h5j.read_h5_json(run["setup_graph"])
            q = json.loads(q) if isinstance(q, str) else q
            raw = np.asarray(h5j.read_h5_json(run["best_parameters"]), float).ravel()
            bounds = h5j.read_h5_json(h["experiment_data"])["parameter_type_bounds"]
        pairs = constrain_inter_grid_cell_spaces(q["parameters"], gr.OPT)
        name = lambda p: (p[0] if isinstance(p[0], list) else p)[1]
        lo = np.array([bounds[name(p)][0] for p in pairs])
        hi = np.array([bounds[name(p)][1] for p in pairs])
        vec = lo + (hi - lo) / (1 + np.exp(-raw))
        graphs = [
            copy.deepcopy(q),
            gr._mode_graph(q, "amplitude_modulation", full),
            gr._mode_graph(q, "frequency_modulation", full),
        ]
        setups = [Setup.from_data(g) for g in graphs]
        for value, pair in zip(vec, pairs):
            for comp, prop in pair if isinstance(pair[0], list) else [pair]:
                for S in setups:
                    set_value(comp, prop, float(value), S)
        homodyne = any(v["component"] == "qhd" for v in q["nodes"].values())
        sens, parts = simulate_setups(setups, freqs, homodyne, host._signal_floor)
        sens = np.asarray(sens).ravel()
        loss = float(np.mean(np.log10(sens / target)))
        v = vac.get(i, {})
        ref = dict(
            name=f"gt-simplified-{i}",
            topology=None,
            band=None,
            source=f"{r['file']}:{r['run']}",
            stored=r["loss"],
            loss=loss,
            loss_vacfix=v.get("vac"),
            homodyne=homodyne,
            signal_floor=host._signal_floor,
            freqs=np.asarray(freqs).tolist(),
            target=target.tolist(),
            sens=sens.tolist(),
            diff=parts,
            setups=[serialize(S) for S in setups],
            limits=dict(hard=3.5e6, soft=2e3, detector=1e-2),
        )
        Path(a.out, f"{ref['name']}.json").write_text(json.dumps(ref))
        print(ref["name"], "stored", r["loss"], "stock re-sim", loss, "vacfix", v.get("vac"), flush=True)


if __name__ == "__main__":
    main()

"""differometor side of the Finesse 3 cross-check (runs in .venv, differometor 0.0.5).

For each design it rebuilds the dfbench UIFO problem (broadband or a GraviTune band grid),
writes the bounded parameter vector into the three setups (space / amplitude / frequency
modulation), re-simulates them with plain differometor and dumps one JSON per design:

  setups      fully resolved nodes + edges of the three setups (what translate.py reads)
  freqs       the problem's frequency grid
  diff        differometor quantum noise, signal transfers, sensitivity, per-port carrier powers
  loss        competition loss (problem._calculate_loss) and the stored optimizer value

The re-simulation from the written setups must reproduce problem.calculate_sensitivity(x);
the check is recorded as `selfcheck_rel` (serialization guard).

    PYTHONPATH=~/Documents/GitHub/differometor-fast/src \
      .venv/bin/python -m lab.finesse_check.reference --out lab/finesse_check/out/ref
"""

import argparse
import json
from pathlib import Path

import jax

jax.config.update("jax_enable_x64", True)
import numpy as np  # noqa: E402

DATA = Path(".journal/day-review-20261011/fused2/data")


def select_designs(n_broad=5, n_fac=5, n_band=3):
    """The design set of the cross-check (deepest stored values first)."""
    out = []
    rows = sorted((json.loads(l) for l in open(DATA / "designs_r3.jsonl")), key=lambda r: r["best"])
    for i, r in enumerate(rows[:n_broad]):
        out.append(
            dict(
                name=f"r3-{i}-{r['topology_seed']}",
                seed=r["topology_seed"],
                band=None,
                x=r["best_bounded"],
                stored=r["best"],
                source=f"designs_r3.jsonl:{r['src']}",
            )
        )
    rows = sorted((json.loads(l) for l in open(DATA / "fac1.jsonl")), key=lambda r: r["best"])
    for i, r in enumerate(rows[:n_fac]):
        out.append(
            dict(
                name=f"fac-{i}-{r['topology_seed']}",
                seed=r["topology_seed"],
                band=None,
                x=r["best_bounded"],
                stored=r["best"],
                source=r["source"],
            )
        )
    rows = [json.loads(l) for l in open(DATA / "results/galvani-20261020.jsonl")]
    rows = [r for r in rows if "t1A-" in r.get("path", "") and r.get("status") == "success"]
    for band in ("29_166", "supernova", "post_merger"):
        sel = sorted((r for r in rows if r["band"] == band), key=lambda r: r["best"])[:n_band]
        for i, r in enumerate(sel):
            out.append(
                dict(
                    name=f"{band}-{i}-{r['topology_seed']}",
                    seed=r["topology_seed"],
                    band=band,
                    x=r["best_bounded"],
                    stored=r["best"],
                    source=r["path"],
                )
            )
    return out


def make_problem(seed, band):
    if band is None:
        from dfbench.problems.uifo.uifo_problem import UIFOProblem

        return UIFOProblem(size=3, topology_seed=seed)
    from differometor_fast.grids import make_uifo_problem
    from differometor_fast.uifo import resolve_grid

    return make_uifo_problem(resolve_grid(band), size=3, topology_seed=seed)


def apply_vector(setups, pairs, x):
    from differometor.utils import set_value

    for value, pair in zip(np.asarray(x, float), pairs):
        group = pair if isinstance(pair[0], (list, tuple)) else [pair]
        for comp, prop in group:
            for S in setups:
                set_value(comp, prop, float(value), S)


def _num(v):
    return float(np.real(np.asarray(v)))


def serialize(S):
    """Plain-JSON copy of a Setup; linked signal amplitudes (power, sqrt) are resolved."""
    nodes = {}
    for name, d in S.nodes(data=True):
        props = {}
        for k, v in d["properties"].items():
            if isinstance(v, tuple):  # linked: (node_property, fn)
                src, fn = v
                node, prop = src.split("_", 1)
                base = _num(S.nodes[node]["properties"][prop])
                props[k] = _num(fn(base))
                props[k + "_link"] = [src, getattr(fn, "__name__", str(fn))]
            else:
                props[k] = _num(v)
        nodes[name] = {**{k: v for k, v in d.items() if k != "properties"}, "properties": props}
    edges = {
        f"{s}_{t}": {
            "source": s,
            "target": t,
            "source_port": d["source_port"],
            "target_port": d["target_port"],
            "properties": {k: _num(v) for k, v in d["properties"].items()},
        }
        for s, t, d in S.edges(data=True)
    }
    return dict(nodes=nodes, edges=edges)


def simulate_setups(setups, freqs, homodyne, floor):
    """Plain differometor run of the three setups; returns the decomposed sensitivity."""
    from differometor.simulate import run_setups
    from differometor.utils import calculate_sensitivities, sensitivity_qamplfreq_noise, calculate_powers
    from differometor.components import power_detector, signal_detector

    res = run_setups(setups, freqs)
    sens = np.asarray(calculate_sensitivities(res, sensitivity_qamplfreq_noise, freqs, homodyne, floor))
    parts = {}
    for key, r in zip(("q", "am", "fm"), res):
        carrier, signal, noise, det_idx = r[0], r[1], r[2], r[3]
        sp = signal_detector(carrier, signal)[det_idx]
        tf = sp[0] - sp[1] if homodyne else sp[0]
        parts[f"{key}_tf_abs"] = np.abs(np.asarray(tf)).tolist()
        if key == "q":
            parts["q_noise"] = np.abs(np.asarray(noise)).reshape(-1, len(freqs)).tolist()
    carrier = np.asarray(res[0][0])[:, 0]
    port_to_index = res[0][-1]
    p = np.asarray(power_detector(carrier))
    parts["port_power"] = {k: float(p[i]) for k, i in port_to_index.items()}
    hard, soft, det = (np.asarray(a).ravel().tolist() for a in calculate_powers(res[0][0], *res[0][3:7]))
    parts["hard"], parts["soft"], parts["detector"] = hard, soft, det
    parts["detector_ports"] = [k for k, i in port_to_index.items() if i in set(np.asarray(res[0][3]).tolist())]
    return sens, parts


def dump_design(d, outdir):
    import jax.numpy as jnp
    from dfbench.problems.base_problem import (
        HARD_SIDE_POWER_THRESHOLD,
        SOFT_SIDE_POWER_THRESHOLD,
        DETECTOR_POWER_THRESHOLD,
    )

    prob = make_problem(d["seed"], d["band"])
    freqs = jnp.asarray(prob._frequencies)
    x = jnp.asarray(d["x"], dtype=jnp.float64)
    sens_problem = np.asarray(prob.calculate_sensitivity(x)).ravel()
    _, loss, penalty, _ = prob._eval_core(x)
    setups = [s for s in prob._setup]
    apply_vector(setups, prob.optimization_pairs, d["x"])
    sens, parts = simulate_setups(setups, freqs, prob._homodyne, prob._signal_floor)
    sens = sens.ravel()
    ref = dict(
        name=d["name"],
        topology_seed=d["seed"],
        topology=prob.topology_string,
        band=d["band"],
        source=d["source"],
        stored=d["stored"],
        loss=float(np.ravel(loss)[0]),
        penalty=float(penalty),
        homodyne=bool(prob._homodyne),
        signal_floor=prob._signal_floor,
        freqs=np.asarray(freqs).tolist(),
        target=np.asarray(prob._target_sensitivities).ravel().tolist(),
        sens=sens.tolist(),
        selfcheck_rel=float(np.max(np.abs(sens / sens_problem - 1))),
        limits=dict(hard=HARD_SIDE_POWER_THRESHOLD, soft=SOFT_SIDE_POWER_THRESHOLD, detector=DETECTOR_POWER_THRESHOLD),
        diff=parts,
        setups=[serialize(S) for S in setups],
    )
    (outdir / f"{d['name']}.json").write_text(json.dumps(ref))
    return ref


def dump_voyager(outdir, band=None):
    """The Voyager reference setups on a grid (target of the loss)."""
    from differometor.setups import voyager

    prob_freqs = make_problem(650941223, band)._frequencies
    setups = [voyager(mode=m)[0] for m in ("space_modulation", "amplitude_modulation", "frequency_modulation")]
    sens, parts = simulate_setups(setups, prob_freqs, True, 1e-20)
    name = f"voyager-{band or 'broadband'}"
    ref = dict(
        name=name,
        band=band,
        homodyne=True,
        signal_floor=1e-20,
        freqs=np.asarray(prob_freqs).tolist(),
        sens=sens.ravel().tolist(),
        diff=parts,
        setups=[serialize(S) for S in setups],
    )
    (outdir / f"{name}.json").write_text(json.dumps(ref))
    return ref


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="lab/finesse_check/out/ref")
    ap.add_argument("--only", nargs="*", help="design names to (re)dump")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for band in (None, "29_166", "supernova", "post_merger"):
        if not (out / f"voyager-{band or 'broadband'}.json").exists():
            dump_voyager(out, band)
    for d in select_designs():
        if a.only and d["name"] not in a.only:
            continue
        if (out / f"{d['name']}.json").exists() and not a.only:
            continue
        r = dump_design(d, out)
        print(
            f"{r['name']:28s} {r['topology']} loss {r['loss']:+.4f} stored {r['stored']:+.4f} "
            f"selfcheck {r['selfcheck_rel']:.1e}",
            flush=True,
        )


if __name__ == "__main__":
    main()

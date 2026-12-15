"""Physics data for the paper's figures, from our best Round-4 designs (library starts, 192 lanes, halving; b163).

Run from the repository root after analysis.py (CPU, float64 reference simulator, about ten minutes):
  JAX_PLATFORMS=cpu .venv/bin/python docs/publications/preprint-202612/paper/design_data.py
Writes design-data.json beside this file:
  designs: per Round-4 topology, the reference loss and feasibility of the run's best design; the loss change when
    every mirror lighter than 1 kg is made 200 kg, and when every squeezer is switched off (0 dB); carrier powers; mass and
    largest port power of every mirror lighter than 1 kg.
  showcase: for one topology, a 200-point strain ASD of the design and of Voyager, per-side carrier powers, the
    component layout, and a scan of the noise loss and feasibility against the tuning of its highest-power
    mirror (offsets from 1e-7 to 3 degrees on each side).
  library: distance of every mirror tuning (reflectivity >= 1 %) in the library (one entry per design) to
    the nearest multiple of 180 degrees.
"""
import gc
import json
import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), ".journal/day-review-20261011/fused2"))
import jax  # noqa: E402
jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402
from dfbench.problems import UIFOProblem  # noqa: E402
from differometor.components import power_detector  # noqa: E402
from differometor.simulate import simulate  # noqa: E402

from lab.valley.starts import pair_key  # noqa: E402
from prune import power_report  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = ".journal/day-review-20261011/fused2/data/lab/raw"
LIB = ".journal/day-review-20261011/fused2/data/assets/lib-v6.json"
ARM = "donor-192-halving"
SHOWCASE = "r4-c3"
OFFSETS = np.concatenate([-np.logspace(0.5, -7, 76), [0.0], np.logspace(-7, 0.5, 76)])  # degrees


def side_powers(p, x):
    """Carrier power at every port side of every component (W), from the reference power detectors."""
    q = simulate(**{**p._q_arrays, "optimized_parameters": jnp.asarray(x)})
    pd = np.asarray(power_detector(q[0])).ravel()
    side = {}
    for k, v in p._q_metadata[4].items():
        c, s = k.split(".")[:2]
        side[f"{c}.{s}"] = max(side.get(f"{c}.{s}", 0.0), float(pd[v]))
    return side


def light_mirror_indices(labels, x):
    # Centre beamsplitters have suspension masses too. This intervention only changes mirrors.
    return [i for i, lab in enumerate(labels)
            if lab.startswith("m") and lab.endswith(":: mass") and x[i] < 1.0]


def light_mirrors(case, run):
    """Mass and largest port power of every mirror lighter than 1 kg in the run's best design."""
    r = json.load(open(f"{RAW}/{run['batch']}/{run['key']}/result.json"))
    p = UIFOProblem(size=3, topology_seed=int(r["topology_seed"]))
    labels = [p._optimization_pair_label(pr) for pr in p.optimization_pairs]
    x = np.asarray(r["best_bounded"], float)
    side = side_powers(p, x)
    out = {}
    for i in light_mirror_indices(labels, x):
        m = labels[i].split(" ::")[0][:-3]  # 'mr33sus :: mass' -> 'mr33'
        out[m] = dict(mass_kg=float(x[i]), power_w=max(v for k, v in side.items() if k.split(".")[0] == m))
    return out


def evaluate(case, run, show):
    r = json.load(open(f"{RAW}/{run['batch']}/{run['key']}/result.json"))
    ts = int(r["topology_seed"])
    p = UIFOProblem(size=3, topology_seed=ts)
    if r["optimization_keys"] != list(map(pair_key, p.optimization_pairs)):
        raise ValueError(f"{case}: parameter order differs from the reference problem")
    labels = [p._optimization_pair_label(pr) for pr in p.optimization_pairs]
    x = np.asarray(r["best_bounded"], float)
    f = lambda y: float(p.objective_function(jnp.asarray(y)))
    loss, aux = p.objective_function_aux(jnp.asarray(x))
    loss = float(loss)
    light = light_mirror_indices(labels, x)
    y = x.copy(); y[light] = 200.0
    heavy = f(y) - loss
    sq = [i for i, lab in enumerate(labels) if lab.endswith(":: db")]
    y = x.copy(); y[sq] = 0.0
    nosq = f(y) - loss
    pw = power_report(p, x)
    out = dict(topology_seed=ts, saved=r["best"], loss=loss, feasible=bool(np.asarray(aux["is_feasible"]).all())
               if "is_feasible" in aux else None, n_light=len(light), heavy_dloss=heavy, squeezers_off_dloss=nosq,
               n_squeezers=len(sq), n_over_1mw=sum(v[0] > 1e6 for v in pw.values()),
               max_power_w=max(v[0] for v in pw.values()))
    if show:
        p200 = UIFOProblem(size=3, topology_seed=ts, n_frequencies=200)
        side = side_powers(p, x)
        mirrors = [c for c in pw if c.startswith("m") and f"{c} :: tuning" in labels]
        top = max(mirrors, key=lambda c: pw[c][0])
        i = labels.index(f"{top} :: tuning")
        scan = []
        for d in OFFSETS:
            y = x.copy(); y[i] = x[i] + d
            lo, ax = p.objective_function_aux(jnp.asarray(y))
            scan.append((float(d), float(np.asarray(ax["sensitivity_loss"]).ravel()[0]),
                         bool(np.asarray(ax["is_feasible"]).ravel()[0])))
        out.update(freq_hz=np.asarray(p200._frequencies).ravel().tolist(),
                   asd_design=np.asarray(p200.calculate_sensitivity(jnp.asarray(x))).ravel().tolist(),
                   asd_voyager=np.asarray(p200._target_sensitivities).ravel().tolist(),
                   power_w={c: v for c, v in pw.items()}, side_w=side, centers=p.centers,
                   boundaries=p.boundaries, params={lab: float(v) for lab, v in zip(labels, x)},
                   scan_component=top, scan_power_w=pw[top][0], tuning_scan=scan)
    return out


def library_census():
    entries = json.load(open(LIB))["entries"]
    seen, dist = set(), []
    for e in entries:
        key = (e["topology_seed"], round(e["loss"], 9))  # rotations repeat a design with the same loss
        if key in seen:
            continue
        seen.add(key)
        kv = e["kv"]  # keys like "'mr11'|'tuning'"; count only parts that reflect at least 1 %
        # mirrors only (names m...): beamsplitter tunings follow a different phase convention
        t = np.array([v for k, v in kv.items() if k.endswith("'tuning'") and k.startswith("'m")
                      and kv.get(k.split("|")[0] + "|'reflectivity'", 0.0) >= 0.01])
        dist += list(np.abs((t + 90) % 180 - 90))
    return dict(designs=len(seen), distances_deg=dist)


def main():
    N = json.load(open(os.path.join(HERE, "numbers.json")))
    path = os.path.join(HERE, "design-data.json")
    out = json.load(open(path)) if os.path.exists(path) else {"designs": {}}
    for case, run in sorted(N["runs"][ARM].items()):
        cached = out["designs"].get(case, {})
        if (cached and all(k.startswith("m") for k in cached.get("light", {}))
                and (case != SHOWCASE or "tuning_scan" in cached)):
            continue
        out["designs"][case] = evaluate(case, run, case == SHOWCASE)
        d = out["designs"][case]
        print(case, f"{d['saved']:+.4f} -> {d['loss']:+.4f}", "heavy", f"{d['heavy_dloss']:+.3f}", "no sq",
              f"{d['squeezers_off_dloss']:+.4f}", ">1MW", d["n_over_1mw"], flush=True)
        json.dump(out, open(path, "w"))
        jax.clear_caches(); gc.collect()
    for case, run in sorted(N["runs"][ARM].items()):
        if "light" not in out["designs"][case]:
            out["designs"][case]["light"] = light_mirrors(case, run)
            print(case, "light mirrors", {k: (round(v["mass_kg"], 3), round(v["power_w"] / 1e3, 1))
                                          for k, v in out["designs"][case]["light"].items()}, "(kg, kW)", flush=True)
            json.dump(out, open(path, "w"))
            jax.clear_caches(); gc.collect()
    out["library"] = library_census()
    out["showcase"] = SHOWCASE
    json.dump(out, open(path, "w"))
    dd = np.array(out["library"]["distances_deg"])
    print("library:", out["library"]["designs"], "designs;", len(dd), "tunings; within 0.01 deg:",
          f"{(dd < 0.01).mean():.3f}")


if __name__ == "__main__":
    main()

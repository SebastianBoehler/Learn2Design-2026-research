"""Evaluate the poster's showcase design with the reference simulator (dfbench/differometor, CPU, float64).

    .venv/bin/python docs/talk-20261211/poster/A1/design_data.py   (from the repo root)

Writes data/design.json: 50-frequency loss and feasibility (official grid), a 200-point strain ASD of the design
and of Voyager over 20 Hz-5 kHz, per-component carrier powers, and the bounded parameters by component.
"""
import json, pathlib, sys
import numpy as np
import jax
import jax.numpy as jnp
jax.config.update("jax_enable_x64", True)
from dfbench.problems import UIFOProblem

ROOT = pathlib.Path(__file__).resolve().parents[4]
SRC = ".journal/day-review-20261011/fused2/data/hx5-20261129/raw/confirm-null/tx-c1-s2/result.json"
sys.path.insert(0, str(ROOT / ".journal/day-review-20261011/fused2"))
from prune import power_report  # noqa: E402

d = json.load(open(ROOT / SRC))
x = np.asarray(d["best_bounded"], float)
ts = int(d["topology_seed"])

p50 = UIFOProblem(size=3, topology_seed=ts)
loss, aux = p50.objective_function_aux(x)
sens50 = np.asarray(p50.calculate_sensitivity(x)).ravel()
ref50 = np.asarray(p50._target_sensitivities).ravel()
p200 = UIFOProblem(size=3, topology_seed=ts, n_frequencies=200)
f = np.asarray(p200._frequencies).ravel()
sens = np.asarray(p200.calculate_sensitivity(x)).ravel()
ref = np.asarray(p200._target_sensitivities).ravel()
pw = power_report(p50, x)
# beam power per (component, side): max over that side's in/out ports, carrier (W)
from differometor.components import power_detector  # noqa: E402
from differometor.simulate import simulate  # noqa: E402
q = simulate(**{**p50._q_arrays, "optimized_parameters": jnp.asarray(x)})
pd = np.asarray(power_detector(q[0])).ravel()
side_w = {}
for k, v in p50._q_metadata[4].items():
    c, side = k.split(".")[:2]
    side_w[f"{c}.{side}"] = max(side_w.get(f"{c}.{side}", 0.0), float(pd[v]))
# ablation of each boundary source: laser power -> 0 or squeezing -> 0 dB, loss change on the official grid
labels = [p50._optimization_pair_label(pr) for pr in p50.optimization_pairs]
ablate = {}
for i, lab in enumerate(labels):
    if lab.endswith(":: power") or lab.endswith(":: db"):
        y = x.copy(); y[i] = 0.0
        ablate[lab.split(" ")[0]] = float(p50.objective_function(y)) - float(loss)
params = {}
for (pair, v) in zip(p50.optimization_pairs, x):
    lab = p50._optimization_pair_label(pair)
    params[lab] = float(v)
# mass ablation: every mirror lighter than 1 kg set to 200 kg (the upper bound)
light = [i for i, lab in enumerate(labels) if lab.endswith(":: mass") and x[i] < 1.0]
y = x.copy(); y[light] = 200.0
ablate["light_mirrors_to_200kg"] = float(p50.objective_function(y)) - float(loss)
light_names = [labels[i].split(" ")[0] for i in light]
out = dict(light_mirrors={n: float(x[i]) for n, i in zip(light_names, light)}, source=SRC, topology_seed=ts, topology=p50.topology_string, centers=p50.centers, boundaries=p50.boundaries,
           optimizer=d.get("optimizer"), budget_s=d.get("budget"), run_best=d["best"],
           loss_ref_f64=float(loss), loss_from_curve=float(np.mean(np.log10(sens50 / ref50))),
           feasible=bool(np.asarray(aux["is_feasible"])),
           freq_hz=f.tolist(), asd_design=sens.tolist(), asd_voyager=ref.tolist(),
           power_w={c: list(v) for c, v in pw.items()}, side_w=side_w,
           ablate_dloss=ablate, params=params)
o = pathlib.Path(__file__).parent / "data/design.json"
json.dump(out, open(o, "w"), indent=1)
print(o, out["loss_ref_f64"], out["loss_from_curve"], out["feasible"], p50.topology_string)

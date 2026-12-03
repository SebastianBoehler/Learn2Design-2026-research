"""One causal route edit on R4 c2 and quantum floor estimates on c2/c9."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from differometor.components import signal_detector
from differometor.simulate import simulate
from differometor.utils import calculate_powers

jax.config.update("jax_enable_x64", True)

DATA = Path(".journal/2026-12-02-deeper-search/overnight/blind")
CASES = {"c2": "41", "c9": "01"}


def evaluate(problem, include_spectra=False):
    pair = problem._q_metadata[0]
    freqs = np.asarray(problem._frequencies).ravel()
    target = np.asarray(problem._target_sensitivities).ravel()

    @jax.jit
    def raw(x):
        ca, sa, q = simulate(**{**problem._q_arrays, "optimized_parameters": x})
        cb, sb, _ = simulate(**{**problem._ampl_arrays, "optimized_parameters": x})
        cc, sc, _ = simulate(**{**problem._freq_arrays, "optimized_parameters": x})

        def detector(c, s):
            ports = signal_detector(c, s)[pair]
            return ports[0] - ports[1] if problem._homodyne else ports[0]

        return (q.ravel(), detector(ca, sa).ravel(), detector(cb, sb).ravel(),
                detector(cc, sc).ravel(), calculate_powers(ca, *problem._q_metadata))

    def measure(x):
        q, gw, a, f, power = raw(jnp.asarray(x))
        h, a, f = [np.maximum(np.abs(v), problem._signal_floor) for v in (gw, a, f)]
        a = a * 4e-9
        f = f * freqs * 1e-8
        q = np.abs(q)
        technical = a**2 + f**2
        total = technical + q**2
        loss = np.log10(np.sqrt(total)/(h*target))
        no_q = np.log10(np.sqrt(technical)/(h*target))
        caps = {k:float(v.max()) for k,v in zip(("hard", "soft", "detector"), power, strict=True)}
        out = {"loss": float(loss.mean()), "q_fraction_median": float(np.median(q**2/total)),
                "q_fraction_by_band": [float(f.mean()) for f in np.array_split(q**2/total, 3)],
                "no_q_loss_fixed_state": float(no_q.mean()), "signal_norm": float(np.linalg.norm(h)),
                "q_asd": q.tolist(), "impl_feasible": all(caps[k] <= v for k,v in problem.power_thresholds.items()),
                "caps": caps}
        if include_spectra:
            out.update(loss_frequency=loss, total_noise_psd=total)
        return out
    return measure


def run(case, squeezer):
    before = time.monotonic()
    data = json.loads((DATA / f"result-{case}.json").read_bytes())
    with redirect_stdout(sys.stderr):
        problem = UIFOProblem(size=3, topology_seed=data["seed"])
    idx = {tuple(p): j for j,p in enumerate(problem.optimization_pairs)
           if not isinstance(p[0], (list, tuple))}
    db, angle = idx[f"boundary{squeezer}", "db"], idx[f"boundary{squeezer}", "angle"]
    x = np.asarray(data["start"]["design"])
    alternatives = {"frozen": x}
    if case == "c2":
        # The added squeeze path enters B and reflects to R at center21.
        x_s = x.copy()
        x_s[idx[("center21", "reflectivity")]] = 1 - 1e-12
        alternatives["activate_squeezer_splitter"] = x_s
    if case == "c9":
        # Seal the originally open injection boundary to measure the interaction with dB.
        x_s = x.copy()
        x_s[idx[("m01", "reflectivity")]] = 1 - 1e-12
        alternatives["seal_squeezer_boundary"] = x_s
    measure = evaluate(problem)
    rows = {}
    for name, state in alternatives.items():
        row = []
        for gain, phase in [(0.,0.), (10.,0.), (10.,45.), (10.,90.), (10.,135.)]:
            v = state.copy()
            v[db], v[angle] = gain, phase
            row.append(measure(v) | {"gain": gain, "angle": phase})
        # Cross-check the reconstructed endpoint against the actual stock scorer.
        for j in (0, 1, 3):
            v = state.copy()
            v[db], v[angle] = row[j]["gain"], row[j]["angle"]
            _, aux = problem.objective_function_aux(jnp.asarray(v))
            row[j].update(stock_loss=float(aux["sensitivity_loss"]), stock_feasible=bool(aux["is_feasible"]))
            np.testing.assert_allclose(row[j]["stock_loss"], row[j]["loss"], atol=1e-10)
            assert row[j]["stock_feasible"] == row[j]["impl_feasible"]
        rows[name] = row
    return dict(case=case, squeezer=squeezer, cap_thresholds=problem.power_thresholds,
                elapsed=time.monotonic()-before, rows=rows)


if __name__ == "__main__":
    for case, port in CASES.items():
        print(json.dumps(run(case, port)), flush=True)

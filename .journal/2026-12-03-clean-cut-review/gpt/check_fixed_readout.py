"""Numerically recover fixed-geometry quantum response to independent squeezers.

A separate squeezed covariance enters linearly. Then the squared quantum ASD
change is B(cosh(u)-1) + sinh(u)(C cos(2theta)+D sin(2theta)), u=dB*ln(10)/10.
Allowing independent dB and phase at each frequency lower-bounds attainable loss.
"""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import time

from check_squeeze_mechanism import DATA, evaluate
import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from scipy.optimize import minimize

ST1 = Path(".journal/day-review-20261011/fused2/data/st1-20261128/finals.jsonl")


def response(measure, x, squeeze, upper):
    baseline = measure(x)
    zero_q = np.square(baseline["q_asd"])
    no_squeeze = baseline["total_noise_psd"]
    angle = np.array([0,45,90,135])
    cosh = np.cosh(upper)-1
    sinh = np.sinh(upper)
    shapes = []
    for db, ph in squeeze:
        sq = []
        for a in angle:
            point = x.copy()
            point[[db,ph]] = [upper/np.log(10)*10,a]
            sq.append(np.square(measure(point)["q_asd"]) - zero_q)
        sq = np.array(sq)
        shapes.append(((sq[0]+sq[2])/(2*cosh), (sq[0]-sq[2])/(2*sinh), (sq[1]-sq[3])/(2*sinh)))
    B, C, D = np.transpose(np.stack(shapes), (1,0,2))

    def pred(z):
        u, angle = np.asarray(z).reshape(2,-1)
        u = u[:,None]
        angle = np.deg2rad(2*angle[:,None])
        return (B*(np.cosh(u)-1) + np.sinh(u)*(C*np.cos(angle)+D*np.sin(angle))).sum(axis=0)

    def loss_change(delta):
        return float(np.mean(0.5*np.log1p(delta/no_squeeze)/np.log(10)))

    def verify(z):
        v = x.copy()
        v[squeeze[:,0]], v[squeeze[:,1]] = z[:len(squeeze)]/np.log(10)*10, z[len(squeeze):]
        actual = measure(v)
        analytic = pred(z)
        err = np.abs(np.square(actual["q_asd"]) - zero_q - analytic)/np.maximum(zero_q, 1e-300)
        return actual, float(err.max()), v

    norm = np.hypot(C,D)
    u_hat = np.arctanh(np.minimum(norm / np.maximum(B, 1e-300), np.tanh(upper)))
    lower = np.sum(B*(np.cosh(u_hat)-1) - norm*np.sinh(u_hat), axis=0)
    rng = np.random.default_rng(20261203)
    n = len(squeeze)
    box = [(0,upper)] * n + [(0,180)] * n
    lower_corner = np.zeros(2*n)
    upper_corner = np.array([p[1] for p in box])
    best = (0., lower_corner)
    for i in range(12):
        start = rng.uniform(lower_corner, upper_corner)
        fit = minimize(lambda z: loss_change(pred(z)), start, method="L-BFGS-B", bounds=box,
                       options={"maxiter":100, "ftol":1e-14, "gtol":1e-12})
        if fit.fun < best[0]:
            best = (fit.fun, fit.x)
    chosen, max_err, vec = verify(best[1])
    sampled_err = max(verify(rng.uniform(lower_corner,upper_corner))[1] for _ in range(8))
    return {"start_loss_0db":baseline["loss"], "q_fraction_median":baseline["q_fraction_median"],
            "best_loss_found":chosen["loss"], "best_change":chosen["loss"]-baseline["loss"],
            "optimistic_best_change": loss_change(lower),
            "q_psd_predict_relative_error_chosen":max_err, "q_psd_predict_relative_error_sampled":sampled_err,
            "caps_equal":chosen["caps"]==baseline["caps"], "caps_feasible":chosen["impl_feasible"],
            "best_settings":{"db":(best[1][:n]/np.log(10)*10).tolist(), "phase":best[1][n:].tolist()}}, vec


def run(case, deep):
    b = time.monotonic()
    with redirect_stdout(sys.stderr):
        problem = UIFOProblem(size=3, topology_seed=deep["topology_seed"])
    pairs = {tuple(p): j for j,p in enumerate(problem.optimization_pairs)
             if not isinstance(p[0],(list,tuple))}
    sq = np.array([(j,pairs[component,"angle"]) for (component,k),j in pairs.items() if k=="db"])
    assert np.allclose(np.array(problem.bounds)[1,sq[:,0]], 10.)
    evaluate_state = evaluate(problem, include_spectra=True)
    sources = {"st1_p3":deep["best_bounded"]}
    if case in {"c2","c9"}:
        sources["lock_template"] = json.loads((DATA / f"result-{case}.json").read_bytes())["start"]["design"]
    rows = {}
    stock = jax.jit(problem.objective_function_aux)
    for label, x in sources.items():
        x = np.asarray(x).copy()
        x[sq[:,0]] = 0.0
        row, state = response(evaluate_state, x, sq, np.log(10))
        _, aux = stock(jnp.asarray(state))
        row.update(stock_loss=float(aux["sensitivity_loss"]), stock_feasible=bool(aux["is_feasible"]))
        np.testing.assert_allclose(row["stock_loss"],row["best_loss_found"], atol=1e-9, rtol=0.)
        rows[label] = row
    return dict(case=case, seed=deep["topology_seed"], seconds=time.monotonic()-b, rows=rows)


if __name__ == "__main__":
    deep_by_case = {r["case"]: r for l in ST1.read_text().splitlines() if (r:=json.loads(l))["label"]=="p3"}
    cases = sys.argv[1:] or ["c2","c9","c10"]
    for c in cases:
        print(json.dumps(run(c, deep_by_case[c])), flush=True)

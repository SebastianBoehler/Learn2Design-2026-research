"""Measure joint and sequential correction of a known stock transfer at equal work."""

import hashlib
import json
from pathlib import Path
import time

import jax
import jax.numpy as jnp
import numpy as np

from lab.agentkit.paths import RAW
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber


def make_measure(problem):
    from differometor.components import signal_detector
    from differometor.simulate import simulate

    @jax.jit
    def measure(x):
        c, s, _ = simulate(**{**problem._q_arrays, "optimized_parameters": x})
        det = signal_detector(c, s)[problem._q_metadata[0]]
        signal = det[0] - det[1] if problem._homodyne else det[0]
        loss, aux = problem.objective_function_aux(x)
        return signal, loss, aux["is_feasible"]

    return measure


class Trial:
    def __init__(self, measure, start, idx, target):
        self.measure, self.start, self.idx = measure, start, idx
        self.target = np.asarray(target)
        self.scale = np.linalg.norm(self.target)
        if not np.isfinite(self.scale) or self.scale <= 0:
            raise ValueError("invalid calibration response")
        self.rows = []

    def __call__(self, values):
        x = self.start.copy()
        x[self.idx] = values
        signal, loss, feasible = self.measure(jnp.asarray(x))
        err = (np.asarray(signal) - self.target) / self.scale
        residual = np.concatenate((err.real, err.imag))
        if not np.isfinite(residual).all() or not np.isfinite(loss):
            raise ValueError("calibration probe returned nonfinite data")
        self.rows.append(dict(tunings=values.tolist(), residual=float(np.linalg.norm(residual)),
                              loss=float(loss), feasible=bool(feasible)))
        return residual


def clip(values, bounds):
    return np.clip(values, *bounds)


def sequential(trial, z, bounds):
    trial(z)
    current = trial.rows[-1]["residual"]
    step = 0.02
    while len(trial.rows) < 64:
        moved = False
        for i in range(len(z)):
            choices = []
            for direction in [-1, 1]:
                if len(trial.rows) >= 64:
                    break
                x = z.copy()
                x[i] += direction * step
                x = clip(x, bounds)
                trial(x)
                choices.append((trial.rows[-1]["residual"], x))
            if choices:
                score, x = min(choices, key=lambda a: a[0])
                if score < current:
                    current, z, moved = score, x, True
        if not moved:
            step *= 0.5


def joint(trial, z, bounds):
    r = trial(z)
    damping = 1e-3
    eye = np.eye(len(z))
    while len(trial.rows) + len(z) + 1 <= 64:
        jac = []
        for i in range(len(z)):
            step = 1e-4 if z[i] + 1e-4 <= bounds[1, i] else -1e-4
            probe = z + step * eye[i]
            jac.append((trial(probe) - r) / step)
        jac = np.column_stack(jac)
        scale = np.linalg.norm(jac, axis=0).max() ** 2
        update = np.linalg.solve(jac.T @ jac + max(1e-20, damping * scale) * eye, jac.T @ r)
        next_z = clip(z - np.clip(update, -0.02, 0.02), bounds)
        candidate = trial(next_z)
        if np.linalg.norm(candidate) < np.linalg.norm(r):
            z, r = next_z, candidate
            damping = max(1e-6, damping / 2)
        else:
            damping = min(1e6, damping * 3)
    # Use any remaining probes for one matched-work, fine local coordinate check.
    for direction in eye:
        if len(trial.rows) >= 64:
            break
        trial(clip(z + 1e-5 * direction, bounds))


def evaluate(case, directory):
    from dfbench.problems import UIFOProblem

    raw = (RAW / "b093-i000-screen-leo" / case / "result.json").read_bytes()
    archived = json.loads(raw)
    p = UIFOProblem(size=3, topology_seed=archived["topology_seed"])
    ref = np.asarray(archived["best_bounded"], dtype=np.float64)
    measure = make_measure(p)
    target, loss, feasible = measure(jnp.asarray(ref))
    if not bool(feasible) or abs(float(loss) - archived["best"]) > 1e-4:
        raise ValueError("reference parity failed")
    idx = np.array([i for i, pair in enumerate(p.optimization_pairs)
                    if len(pair) == 2 and isinstance(pair[1], str) and pair[1] == "tuning"][:3])
    if len(idx) != 3:
        raise ValueError("need three scalar tuning coordinates")
    start = ref.copy()
    start[idx] += np.where(start[idx] > 0, -1.0, 1.0) * np.array([0.02, 0.03, 0.04])
    limits = np.asarray(p.bounds)[:, idx]
    bounds = np.stack((np.maximum(limits[0], start[idx] - .08),
                       np.minimum(limits[1], start[idx] + .08)))
    arms = {}
    for method in (sequential, joint):
        trial = Trial(measure, start, idx, target)
        since = time.monotonic()
        method(trial, start[idx], bounds)
        if len(trial.rows) != 64:
            raise ValueError("unmatched measurement counts")
        physical = [row for row in trial.rows if row["feasible"]]
        arms[method.__name__] = dict(rows=trial.rows, seconds=time.monotonic() - since,
                                    lowest_loss=min(physical, key=lambda row: row["loss"], default=None),
                                    lowest_residual=min(physical, key=lambda row: row["residual"], default=None))
        print(case, method.__name__, arms[method.__name__]["lowest_residual"], flush=True)
    write_json_durable_no_clobber(directory / f"fit-{case}.json",
                                 dict(case=case, seed=archived["topology_seed"], reference_loss=float(loss),
                                      source_sha256=hashlib.sha256(raw).hexdigest(),
                                      axes=[p.optimization_pairs[i] for i in idx], arms=arms))


if __name__ == "__main__":
    jax.config.update("jax_enable_x64", True)
    for name in ("r3-c1-s2", "r3-c3-s2"):
        evaluate(name, Path(__file__).parent)

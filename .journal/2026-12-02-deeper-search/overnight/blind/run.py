"""One blind development case with matched cap-aware optical and stock searches."""

import argparse
import hashlib
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from scipy.special import expit, logit

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "lab/dx1"))
from template import roles  # noqa: E402

RADII = ((.001, .3), (.01, .7), (.1, 1.5), (1e-5, .15), (1e-4, .25),
         (.001, .5), (.005, .75), (.02, 1.))
POLISH_RADII = ((1e-4, .15), (.001, .3), (.005, .5))


def make_probe(problem):
    from differometor.components import signal_detector
    from differometor.simulate import simulate

    @jax.jit
    def probe(x):
        c, s, q = simulate(**{**problem._q_arrays, "optimized_parameters": x})
        det = signal_detector(c, s)[problem._q_metadata[0]]
        transfer = det[0] - det[1] if problem._homodyne else det[0]
        loss, aux = problem.objective_function_aux(x)
        floor = problem._signal_floor
        ratio = jnp.log10(jnp.maximum(jnp.abs(q), floor) / jnp.maximum(jnp.abs(transfer), floor))
        return loss, aux["is_feasible"], aux["power_values"], transfer, ratio

    return probe


class Experiment:
    def __init__(self, problem, template, row):
        self.x0 = np.asarray(row["best_bounded"], dtype=np.float64)
        self.bounds = np.asarray(problem.bounds)
        self.caps = problem.power_thresholds
        self.probe = make_probe(problem)
        index = {(a, b): i for i, pair in enumerate(problem.optimization_pairs)
                 if len(pair) == 2 and isinstance(pair[1], str) for a, b in [pair]}
        route = roles(template)
        components = [*route["etm"], route["prm"], route["srm"], route["bs"]]
        self.axes = [(component, prop, index[(component, prop)])
                     for prop in ("tuning", "reflectivity") for component in components
                     if (component, prop) in index]
        if self.axes[:2] != [(component, "tuning", index[(component,"tuning")]) for component in route["etm"]]:
            raise ValueError("two explicit arm tuning coordinates are required")
        self.lasers = [i for (_, prop), i in index.items() if prop == "power"]
        if not self.lasers:
            raise ValueError("template has no adjustable laser")
        self.basis = np.eye(len(self.axes))
        self.basis[:2, :2] = np.array([[1., 1.], [1., -1.]]) / np.sqrt(2.)

    def propose(self, x, direction, radius):
        out = x.copy()
        for delta, (_, prop, i) in zip(self.basis @ direction, self.axes, strict=True):
            if prop == "tuning":
                out[i] = np.clip(out[i] + radius[0] * delta, *self.bounds[:, i])
            else:
                log_odds = logit(np.clip(out[i], 1e-12, 1 - 1e-12))
                out[i] = expit(log_odds + radius[1] * delta)
        return out

    def evaluate(self, x):
        _, _, raw_powers, _, _ = self.probe(jnp.asarray(x))
        utilization = max(float(np.max(raw_powers[key])) / cap for key, cap in self.caps.items())
        if not np.isfinite(utilization) or utilization < 0:
            raise ValueError("nonfinite power utilization")
        factor = min(1., .999 / utilization) if utilization > 0 else 1.
        adjusted = x.copy()
        adjusted[self.lasers] *= factor
        loss, feasible, powers, transfer, ratio = self.probe(jnp.asarray(adjusted))
        maxima = {key: float(np.max(powers[key])) for key in self.caps}
        expected = all(maxima[key] <= self.caps[key] for key in self.caps)
        if bool(feasible) != expected:
            raise ValueError("cap/group mismatch")
        if not np.isfinite(loss) or not np.isfinite(transfer).all() or not np.isfinite(ratio).all():
            raise ValueError("nonfinite stock result")
        return adjusted, dict(loss=float(loss), feasible=expected, power_max=maxima, factor=factor,
                              signal_norm=float(np.linalg.norm(transfer)), log_ratio=np.asarray(ratio).ravel().tolist())

    def round_search(self, start, reference_ratio, criterion, radii, seed):
        rng = np.random.default_rng(seed)
        x, current = start
        rows, best = [], start
        for radius in radii:
            q, _ = np.linalg.qr(rng.standard_normal((len(self.axes), len(self.axes))))
            dirs = q.T[:4]
            batch = []
            for direction in np.vstack((dirs, -dirs)):
                candidate, metrics = self.evaluate(self.propose(x, direction, radius))
                change = np.array(metrics["log_ratio"]) - reference_ratio
                metrics["physics"] = float(change.mean() + .25 * max(b.mean() for b in np.array_split(change, 3)))
                metrics["design"] = candidate.tolist()
                rows.append(dict(metrics, radius=radius))
                if metrics["feasible"]:
                    batch.append((candidate, metrics))
                    if metrics["loss"] < best[1]["loss"]:
                        best = (candidate, metrics)
            if batch:
                y, result = min(batch, key=lambda a: a[1][criterion])
                if result[criterion] < current[criterion]:
                    x, current = y, result
        return rows, best


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=("c2", "c8", "c9"))
    args = parser.parse_args()
    from dfbench.problems import UIFOProblem

    jax.config.update("jax_enable_x64", True)
    source = HERE / f"input-{args.case}.json"
    raw = source.read_bytes()
    item = json.loads(raw)
    problem = UIFOProblem(size=3, topology_seed=item["row"]["topology_seed"])
    if problem.topology_string != item["topology"]:
        raise ValueError("frozen topology mismatch")
    experiment = Experiment(problem, item["template"], item["row"])
    started = time.monotonic()
    x, start = experiment.evaluate(experiment.x0)
    if not start["feasible"]:
        raise ValueError("cap-projected starting template is infeasible")
    start.update(physics=0., design=x.tolist())
    base_ratio = np.asarray(start["log_ratio"])
    arms = {}
    for treatment, criterion in (("guided", "physics"), ("control", "loss")):
        print(args.case, treatment, "started", flush=True)
        t = time.monotonic()
        search, selected = experiment.round_search((x, start), base_ratio, criterion, RADII, 261203)
        polish, winner = experiment.round_search(selected, base_ratio, "loss", POLISH_RADII, 261204)
        assert len(search) == 64 and len(polish) == 24
        arms[treatment] = dict(search=search, polish=polish, choice=selected[1], best=winner[1],
                               probes=2 * (len(search) + len(polish)), seconds=time.monotonic() - t)
        print(args.case, treatment, winner[1]["loss"], flush=True)
    write_json_durable_no_clobber(HERE / f"result-{args.case}.json", dict(
        case=args.case, seed=item["row"]["topology_seed"], input_sha256=hashlib.sha256(raw).hexdigest(),
        source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        axes=experiment.axes, caps=experiment.caps, start=start, arms=arms, setup_probes=2,
        seconds=time.monotonic() - started, jax=jax.__version__))


if __name__ == "__main__":
    main()

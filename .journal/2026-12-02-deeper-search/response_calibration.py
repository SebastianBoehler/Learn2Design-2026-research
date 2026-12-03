"""Reconcile per-space complex strain injections with the unmodified stock scorer."""

import hashlib
import json
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np

from lab.agentkit.paths import RAW
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from lab.realistic_noise.signals import responses, rhs


def calibrate(path, row_index=None):
    from dfbench.problems import UIFOProblem
    from differometor.components import signal_detector
    from differometor.setups import Setup
    from differometor.simulate import run_build_step, simulate

    raw = path.read_bytes()
    archived = json.loads(raw if row_index is None else raw.splitlines()[row_index])
    problem = UIFOProblem(size=3, topology_seed=archived["topology_seed"])
    x = jnp.asarray(archived["best_bounded"], dtype=jnp.float64)
    stock_loss, aux = problem.objective_function_aux(x)
    carrier, signals, q = jax.jit(simulate)(**{**problem._q_arrays, "optimized_parameters": x})
    detectors = problem._q_metadata[0]
    stock = np.asarray(signal_detector(carrier, signals)[detectors])
    stock = stock[0] - stock[1] if problem._homodyne else stock[0]
    setup = Setup.from_data(problem._setup[0].to_data())
    sources = [(name, d["target"], d["properties"]["phase"])
               for name, d in setup.nodes(data=True) if d["component"] == "signal"]
    for name, _, _ in sources:
        setup.nodes[name]["properties"]["phase"] = 0.0
    pairs = list(problem.optimization_pairs) + [[name, "amplitude"] for name, _, _ in sources]
    arrays, new_detectors, *_ = run_build_step(setup, [("f", "frequency")], problem._frequencies, pairs)
    np.testing.assert_array_equal(detectors, new_detectors)
    tagged = jnp.concatenate((x, jnp.arange(1, len(sources) + 1, dtype=x.dtype)))
    ins = np.asarray(jax.jit(rhs)(arrays, tagged))[0]
    active = np.flatnonzero(np.abs(ins) > 0)
    np.testing.assert_allclose(np.sort(np.abs(ins[active])), np.arange(1, len(sources) + 1))
    row_ids = active[np.argsort(np.abs(ins[active]))]
    components = np.asarray(jax.jit(lambda a: responses(
        arrays, a, row_ids, detectors, problem._homodyne))(tagged))
    signed = np.exp(1j * np.deg2rad([phase for _, _, phase in sources]))[:, None] * components
    summed = signed.sum(axis=0)
    scale = np.linalg.norm(stock)
    if not np.isfinite(scale) or scale == 0:
        raise ValueError(f"{path}: stock signal cannot calibrate the response")
    discrepancy = np.linalg.norm(summed - stock) / scale
    measured = aux["sensitivity_loss"] if row_index is not None else stock_loss
    loss_delta = float(measured) - archived["best"]
    coherence = np.abs(summed) / np.maximum(np.abs(signed).sum(axis=0), np.finfo(float).tiny)
    return dict(source=str(path), source_sha256=hashlib.sha256(raw).hexdigest(), source_row=row_index,
                topology_seed=archived["topology_seed"], stock_loss=float(stock_loss),
                stock_sensitivity_loss=float(aux["sensitivity_loss"]), topology=problem.topology_string,
                power_max={k: float(np.max(v)) for k, v in aux["power_values"].items()},
                archive_loss=archived["best"], loss_delta=loss_delta, feasible=bool(aux["is_feasible"]),
                signal_relative_error=float(discrepancy), signal_norm=float(scale), jax=jax.__version__,
                homodyne=bool(problem._homodyne), source_count=len(sources),
                median_coherence=float(np.median(coherence)),
                frequencies=np.asarray(problem._frequencies).ravel().tolist(),
                source_targets=[target for _, target, _ in sources],
                contributions_real=signed.real.tolist(), contributions_imag=signed.imag.tolist(),
                stock_real=stock.real.tolist(), stock_imag=stock.imag.tolist(),
                quantum_noise=np.abs(np.asarray(q)).tolist())


def main():
    jax.config.update("jax_enable_x64", True)
    source = RAW / "b093-i000-screen-leo"
    for case in ("r3-c1-s2", "r3-c3-s2"):
        row = calibrate(source / case / "result.json")
        print(case, row["loss_delta"], row["signal_relative_error"], row["median_coherence"], flush=True)
        write_json_durable_no_clobber(Path(__file__).with_name(f"response-{case}.json"), row)


if __name__ == "__main__":
    main()

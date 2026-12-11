"""Bounded Objective integration shared by the runner, parity and rescoring."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import importlib
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys
from time import perf_counter

import jax
import jax.numpy as jnp
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem
from dfbench.problems.base_problem import squashed_relu_penalty

from lab.valley.chart import Chart

jax.config.update("jax_enable_x64", True)
MAX_CHUNK = 12


def chunk_limit():
    return 4 if sys.platform == "darwin" and jax.default_backend() == "cpu" else MAX_CHUNK


def _head(path):
    process = subprocess.run(["git", "-C", str(path), "rev-parse", "HEAD"],
                             capture_output=True, text=True, check=False)
    return process.stdout.strip() if process.returncode == 0 else None


def _fingerprint(path):
    files = sorted(p for p in path.rglob("*") if p.is_file() and p.suffix in
                   {".py", ".json", ".c", ".h", ".cpp", ".hpp"})
    digest = hashlib.sha256()
    for file in files:
        digest.update(str(file.relative_to(path)).encode() + b"\0")
        digest.update(hashlib.sha256(file.read_bytes()).digest())
    return digest.hexdigest()


def import_fast_core():
    """Return local difo (0.2.x) or the clusters' pre-rename differometor_fast (0.1.x)."""
    for name in ("difo", "differometor_fast"):
        try:
            return importlib.import_module(name)
        except ModuleNotFoundError as error:
            if error.name != name:
                raise
    raise ModuleNotFoundError("Set PYTHONPATH to a difo or differometor_fast src checkout")


def make_objective(seed, core, nfreq=50, budget=None, max_evals=None, penalty_weight=1.):
    options = dict(max_time=budget, max_evals=max_evals, save_params_history=False,
                   save_time_steps=True, verbose=0)
    identity = dict(name=core, fast=core == "difo", dfbench_version=version("dfbench"),
                    differometor_version=version("differometor"), jax_version=jax.__version__)
    if core == "reference":
        obj = Objective(UIFOProblem(size=3, topology_seed=seed, n_frequencies=nfreq), **options)
    elif core == "difo":
        difo = import_fast_core()

        import inspect

        path = Path(difo.__file__).resolve().parent
        factory = Path(inspect.getsourcefile(difo.make_fast_objective)).resolve()
        source = _fingerprint(path)
        public = Path.home() / "Documents/GitHub/difo-public/src/difo"
        public_source = _fingerprint(public) if public.is_dir() else None
        obj = difo.make_fast_objective(seed, kind="root", jit_vmaps=True,
                                       allow_unverified=nfreq != 50,
                                       problem_kwargs=dict(n_frequencies=nfreq), **options)
        identity.update(kind="root", engine="v1", jit_vmaps=True, package=difo.__name__,
                        difo_path=str(path), factory=str(factory),
                        difo_version=difo.__version__, source_sha256=source, source_head=_head(path),
                        public_path=str(public), public_head=_head(public) if public_source else None,
                        public_source_sha256=public_source,
                        matches_local_public_source=source == public_source if public_source else None,
                        fast_info=obj._problem._fast_info)
    else:
        raise ValueError(f"unknown evaluator {core!r}")
    obj.set_space_mode(unbounded=False)
    if penalty_weight != 1.:
        obj.set_penalty_fn(lambda power, limit: penalty_weight * squashed_relu_penalty(power, limit))
    identity.update(frequencies_hz=np.asarray(obj._problem._frequencies).tolist(),
                    power_thresholds=obj.power_thresholds)
    return obj, identity


@dataclass
class Batch:
    bounded: np.ndarray
    losses: np.ndarray
    gradients: np.ndarray
    sensitivity: np.ndarray
    penalties: np.ndarray
    feasible: np.ndarray
    elapsed: float
    logged_at: float | None
    evaluation_seconds: float
    chart_seconds: float
    compilation_seconds: float


class Evaluator:
    def __init__(self, objective, gamma):
        self.obj = objective
        self.chart = Chart(objective.optimization_pairs, objective.bounds, gamma)

    def evaluate(self, y):
        obj = self.obj
        if not 1 <= len(y) <= MAX_CHUNK:
            raise ValueError("the evaluator accepts 1–12 queries per call")
        start = perf_counter()
        spans = []
        previous_count = obj.eval_count
        phase = "chart"

        def observe(event, begin, end, **kwargs):
            if event in {"/jax/core/compile/backend_compile_duration",
                         "/jax/core/compile/jaxpr_to_mlir_module_duration",
                         "/jax/core/compile/jaxpr_trace_duration"}:
                spans.append((phase, begin, end))

        jax.monitoring.register_event_time_span_listener(observe)
        try:
            coordinates = jnp.asarray(y)
            x = self.chart.batch_forward(coordinates).block_until_ready()
            phase = "evaluation"
            call_start = perf_counter()
            losses, grad_x, aux = jax.block_until_ready(obj.vmap_value_and_grad_aux(x))
            evaluation = perf_counter() - call_start
            phase = "chart"
            grad_y = self.chart.batch_pullback(coordinates, grad_x).block_until_ready()
            bounded, losses, gradients, sensitivity, penalties, feasible = map(
                np.asarray, (x, losses, grad_y, aux["sensitivity_loss"], aux["penalty"], aux["is_feasible"]))
        finally:
            jax.monitoring.unregister_event_time_span_listener(observe)
        elapsed = perf_counter() - start
        # The compilation spans nest. Merge them before attributing elapsed time.
        compilation = dict(chart=0., evaluation=0.)
        cursor = 0.
        for phase, begin, end in sorted(spans, key=lambda span: span[1]):
            compilation[phase] += max(0., end - max(begin, cursor))
            cursor = max(cursor, end)
        added = obj.eval_count - previous_count
        if added not in {0, len(y)}:
            raise RuntimeError(f"Objective logged {added} rows from a {len(y)}-row call")
        logged_at = obj._time_steps[-1] if added else None
        return Batch(bounded, losses, gradients, sensitivity, penalties, feasible, obj.time_elapsed,
                     logged_at, max(0., evaluation - compilation["evaluation"]),
                     max(0., elapsed - evaluation - compilation["chart"]), sum(compilation.values()))

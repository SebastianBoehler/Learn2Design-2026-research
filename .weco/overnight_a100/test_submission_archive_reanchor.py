from __future__ import annotations

import ast
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

import jax.numpy as jnp
import numpy as np


SOURCE = (
    Path(__file__).with_name("submission_candidate_archive20_archive60")
    / "submission.py"
)


def load_submission():
    spec = importlib.util.spec_from_file_location("archive_reanchor_submission", SOURCE)
    if spec is None or spec.loader is None:
        raise RuntimeError("submission module cannot be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class TimedObjective:
    def __init__(self) -> None:
        self.max_time = 5.0
        self.time_elapsed = 0.0
        self.events: list[str] = []
        self.evaluated_params: list[np.ndarray] = []

    @property
    def budget_exceeded(self) -> bool:
        return self.time_elapsed >= self.max_time

    def warmup_value_and_grad_aux(self) -> None:
        self.events.append("warmup")

    def start_logging(self) -> None:
        self.events.append("start_logging")

    def random_params_unbounded(self, *, rng_key):
        del rng_key
        self.events.append("random_params")
        return jnp.asarray([1.0, -1.0])

    def value_and_grad_aux(self, params):
        self.events.append("evaluate")
        self.evaluated_params.append(np.asarray(params).copy())
        self.time_elapsed += 1.0
        loss = jnp.asarray(1.0 if len(self.evaluated_params) == 1 else 2.0)
        grad = jnp.asarray([1.0, -1.0])
        return loss, grad, {"is_feasible": jnp.asarray(True)}


class ArchiveReanchorSubmissionTest(unittest.TestCase):
    def test_defines_one_legal_instantiable_algorithm(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"))
        classes = [node.name for node in tree.body if isinstance(node, ast.ClassDef)]

        self.assertEqual(classes, ["MyAlgorithm"])
        self.assertNotIn("differometor", SOURCE.read_text().lower())
        load_submission().MyAlgorithm()

    def test_target_base_is_created_after_logging(self) -> None:
        module = load_submission()
        objective = TimedObjective()

        with patch.object(module.MyAlgorithm, "prepare", return_value=(7, None)):
            module.MyAlgorithm().optimize(objective, random_seed=7)

        self.assertLess(
            objective.events.index("start_logging"),
            objective.events.index("random_params"),
        )

    def test_restores_best_feasible_params_at_20_and_60_percent(self) -> None:
        module = load_submission()
        objective = TimedObjective()

        with patch.object(module.MyAlgorithm, "prepare", return_value=(7, None)):
            module.MyAlgorithm().optimize(objective, random_seed=7)

        first = objective.evaluated_params[0]
        np.testing.assert_allclose(objective.evaluated_params[1], first)
        np.testing.assert_allclose(objective.evaluated_params[3], first)


if __name__ == "__main__":
    unittest.main()

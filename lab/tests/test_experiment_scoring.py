"""Official endpoint rules without historical method/telemetry admission gates."""
import json
import math
from types import SimpleNamespace

import numpy as np
import pytest

from lab.experiment_scoring import compare_panel, endpoint, objective_trace


def row(seconds, losses, feasible):
    return dict(seconds=seconds, losses=losses, feasible=feasible)


def scored(loss):
    return endpoint([row(1, [loss], [True])], budget_seconds=14400)


def test_sparse_early_endpoint_and_arbitrary_batch_sizes_are_valid():
    result = endpoint([row(0, [.5], [True]),
                       row(1, [-9, -.2] + [.4] * 19, [False] + [True] * 20)],
                      budget_seconds=14400)
    assert result["score"] == -.2
    assert result["best_seconds"] == 1
    assert result["value_samples"] == 22
    assert result["status"] == "feasible"


def test_only_timely_member_specific_physical_feasibility_counts():
    trace = [row(0, [-100, .3], [False, True]), row(14400, [-.2], [True]),
             row(14400.01, [-5], [True])]
    result = endpoint(trace, budget_seconds=14400)
    assert result["score"] == -.2
    assert result["excluded_late_samples"] == 1
    assert result["feasible_samples"] == 2


def test_no_feasible_requires_exact_same_case_organizer_replacement():
    trace = [row(1, [-8, .01], [False, False])]
    missing = endpoint(trace, budget_seconds=10)
    assert missing["status"] == "missing_organizer_baseline"
    assert missing["score"] is None
    replaced = endpoint(trace, budget_seconds=10, organizer_baseline=-.125)
    assert replaced["status"] == "organizer_baseline"
    assert replaced["score"] == -.125
    assert replaced["best_feasible_loss"] is None
    assert endpoint([], budget_seconds=10)["score"] is None


@pytest.mark.parametrize("loss,sign", [(None, "Infinity"), (float("nan"), "Infinity"),
                                      (float("inf"), "Infinity"),
                                      (float("-inf"), "-Infinity")])
def test_nonfinite_feasible_is_not_replaced_or_written_as_invalid_json(loss, sign):
    result = endpoint([row(1, [loss], [True])], budget_seconds=10, organizer_baseline=.2)
    assert result["status"] == "nonfinite_feasible"
    assert result["score"] is None
    assert result["nonfinite_score"] == sign
    json.dumps(result, allow_nan=False)


def test_nan_coercion_does_not_mask_finite_feasible_minimum():
    result = endpoint([row(1, [math.nan, .4, .3], [True, True, False])], budget_seconds=10)
    assert result["score"] == .4
    assert result["feasible_samples"] == 2


def test_public_objective_trace_preserves_scalar_batch_and_derivative_histories():
    obj = SimpleNamespace(time_steps=[1, 2, 3, 4],
                          loss_history=[np.float32(.5), np.array([3., -2., .25]),
                                        np.array([math.nan, math.nan]), np.array([math.inf])],
                          is_feasible_history=[np.bool_(True), np.array([False, False, True]),
                                               None, np.array([True])],
                          sensitivity_loss_history=[-5., [-6., -7., -8.], None, [-9.]])
    trace = objective_trace(obj)
    assert trace[2] == row(3., [None, None], [None, None])
    assert trace[3]["losses"] == ["Infinity"]
    assert endpoint(trace, budget_seconds=10)["score"] == .25
    assert endpoint(trace, budget_seconds=10)["derivative_placeholders"] == 2
    json.dumps(trace, allow_nan=False)


@pytest.mark.parametrize("losses,flags,error", [([1.], [None], "lacks feasibility"),
                                              ([[1., 2.]], [True], "batch losses")])
def test_missing_aux_is_persistable_but_not_scoreable(losses, flags, error):
    obj = SimpleNamespace(time_steps=[1], loss_history=losses, is_feasible_history=flags)
    trace = objective_trace(obj)
    assert trace[0]["losses"] == np.asarray(losses[0]).reshape(-1).tolist()
    json.dumps(trace, allow_nan=False)
    with pytest.raises(ValueError, match=error):
        endpoint(trace, budget_seconds=10)


def test_misaligned_history_lengths_cannot_silently_truncate_evidence():
    obj = SimpleNamespace(time_steps=[1], loss_history=[1.], is_feasible_history=[])
    with pytest.raises(ValueError, match="not aligned"):
        objective_trace(obj)


@pytest.mark.parametrize("trace", [[row(-1, [1.], [True])],
                                   [row(2, [1.], [True]), row(1, [1.], [True])],
                                   [row(math.nan, [1.], [True])],
                                   [row(1, [1.], ["true"])],
                                   [row(1, [1.], [None])],
                                   [row(1, [1., 2.], [True])]])
def test_malformed_trace_cannot_create_a_score(trace):
    with pytest.raises(ValueError):
        endpoint(trace, budget_seconds=10)


def test_mean_gain_is_not_vetoed_by_win_count_or_worst_harm():
    plan = {"a": ["0"], "b": ["0"]}
    result = compare_panel({"a": {"0": scored(.2)}, "b": {"0": scored(-.1)}},
                           {"a": {"0": scored(-.2)}, "b": {"0": scored(.1)}},
                           expected_reference=plan, expected_candidate=plan)
    assert result["delta"] == pytest.approx(-.1)
    assert result["candidate_better"] is True
    assert result["risk_diagnostics"]["worst_delta"] == pytest.approx(.2)
    assert result["risk_diagnostics"]["wins"] == 1
    assert result["risk_diagnostics"]["harms"] == 1


def test_planned_unequal_repeats_are_averaged_within_case_first():
    reference = {"a": {"0": scored(0)}, "b": {"0": scored(0)}}
    candidate = {"a": {"0": scored(-1), "1": scored(1)}, "b": {"0": scored(1)}}
    result = compare_panel(reference, candidate,
                           expected_reference={"a": ["0"], "b": ["0"]},
                           expected_candidate={"a": ["0", "1"], "b": ["0"]})
    assert result["delta"] == .5  # Not pooled 1/3 or best-repeat zero.
    assert result["candidate"]["a"]["mean"] == 0


@pytest.mark.parametrize("missing", ["run", "baseline"])
def test_missing_expected_repeat_blocks_panel_mean_without_dropping_case(missing):
    reference = {"a": {"0": scored(0)}, "b": {"0": scored(0)}}
    candidate = {"a": {"0": scored(-1)}, "b": {"0": scored(1)}}
    if missing == "baseline":
        candidate["a"]["1"] = endpoint([], budget_seconds=10)
    result = compare_panel(reference, candidate,
                           expected_reference={"a": ["0"], "b": ["0"]},
                           expected_candidate={"a": ["0", "1"], "b": ["0"]})
    assert result["complete"] is False
    assert result["delta"] is None
    assert result["candidate_better"] is None
    assert result["missing_cases"] == ["a"]
    assert result["candidate"]["a"]["missing_replicates"] == ["1"]
    assert result["case_deltas"]["b"] == 1


def test_infinite_scores_remain_complete_but_equal_infinities_are_undefined():
    plan = {"a": ["0"]}
    positive_infinity = {"a": {"0": scored(math.nan)}}
    result = compare_panel({"a": {"0": scored(1)}}, positive_infinity,
                           expected_reference=plan, expected_candidate=plan)
    assert result["complete"] and result["comparison_defined"]
    assert result["nonfinite_delta"] == "Infinity"
    assert result["candidate_better"] is False
    result = compare_panel(positive_infinity, positive_infinity,
                           expected_reference=plan, expected_candidate=plan)
    assert result["complete"] and not result["comparison_defined"]
    assert result["candidate_better"] is None
    json.dumps(result, allow_nan=False)


@pytest.mark.parametrize("candidate_budgets", [[30, 30], [30, 14400]])
def test_mixed_horizons_report_arithmetic_without_better_policy_verdict(candidate_budgets):
    plan = {"a": ["0"], "b": ["0"]}
    reference = {case: {"0": scored(1)} for case in plan}
    candidate = {case: {"0": endpoint([row(1, [0], [True])], budget_seconds=budget)}
                 for case, budget in zip(plan, candidate_budgets, strict=True)}
    result = compare_panel(reference, candidate,
                           expected_reference=plan, expected_candidate=plan)
    assert result["complete"] and result["comparison_defined"]
    assert result["delta"] == -1
    assert result["reference_budgets_seconds"] == [14400]
    assert result["candidate_budgets_seconds"] == sorted(set(candidate_budgets))
    assert not result["equal_horizons"]
    assert result["candidate_better"] is None


def test_panel_rejects_missing_horizon_instead_of_guessing():
    plan = {"a": ["0"]}
    result = scored(1)
    del result["budget_seconds"]
    with pytest.raises(ValueError, match="budget_seconds"):
        compare_panel({"a": {"0": result}}, {},
                      expected_reference=plan, expected_candidate=plan)


def test_unplanned_results_cannot_silently_change_comparison():
    plan = {"a": ["0"]}
    with pytest.raises(ValueError, match="unexpected replicate"):
        compare_panel({"a": {"0": scored(1), "1": scored(2)}}, {},
                      expected_reference=plan, expected_candidate=plan)
    with pytest.raises(ValueError, match="same planned cases"):
        compare_panel({}, {}, expected_reference=plan, expected_candidate={"b": ["0"]})


def analytic_objective(tmp_path):
    from dfbench import ContinuousProblem, Objective
    import jax.numpy as jnp

    class AnalyticProblem(ContinuousProblem):
        optimization_pairs = [("x", "value")]

        @property
        def bounds(self):
            return jnp.array([[-2.], [2.]])

        def to_spec(self):
            return {"type": "AnalyticProblem", "params": {}}

        def objective_function(self, x):
            return jnp.sum(x ** 2) + .25

        def objective_function_aux(self, x):
            return self.objective_function(x), {"is_feasible": x[0] >= 0}

    return Objective(AnalyticProblem(), max_time=20,
                     save=["batched_loss", "batched_is_feasible"],
                     checkpoint_dir=tmp_path, display_mode="log")


def test_actual_objective_admission_with_derivatives_and_custom_total_loss(tmp_path):
    import jax.numpy as jnp

    objective = analytic_objective(tmp_path)
    objective.start_logging()
    objective.value(jnp.array([.3]))
    objective.vmap_value(jnp.array([[-.1], [.5]]))
    objective.grad(jnp.array([0.]))
    objective.vmap_hessian(jnp.array([[0.], [0.]]))
    trace = objective_trace(objective)
    result = endpoint(trace, budget_seconds=20)
    assert result["score"] == pytest.approx(.34)
    assert result["value_samples"] == 3
    assert result["feasible_samples"] == 2
    assert result["derivative_placeholders"] == 3
    json.dumps(trace, allow_nan=False)


def test_actual_manual_log_without_aux_preserves_preceding_science(tmp_path):
    import jax.numpy as jnp

    objective = analytic_objective(tmp_path)
    objective.start_logging()
    objective.value(jnp.array([.3]))
    params = jnp.array([.1])
    loss = objective.value_function()(params)
    objective.log_evaluation(params=params, loss=loss)
    trace = objective_trace(objective)
    assert len(trace) == 2
    assert trace[0]["feasible"] == [True]
    assert trace[1]["feasible"] == [None]
    assert trace[1]["losses"] == pytest.approx([.26])
    json.dumps(trace, allow_nan=False)
    with pytest.raises(ValueError, match="lacks feasibility"):
        endpoint(trace, budget_seconds=20)

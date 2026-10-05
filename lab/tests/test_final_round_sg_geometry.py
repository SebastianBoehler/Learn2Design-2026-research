"""Finite-step/all-constraint regressions for the final-round SG chart."""
from pathlib import Path
from types import SimpleNamespace
import hashlib

import numpy as np
import pytest
from jax import config

from lab.final_round_sg import geometry
from lab.final_round_sg.algorithm import fork_text, load
from lab.final_round_sg.model import Budget, ProbeBudgetExhausted
from lab.reset_age.patch import source_text

config.update('jax_enable_x64', True)


def test_lp_models_a_constraint_that_top_four_filter_could_omit():
    u, scales = np.array([.5]), np.array([.25])
    utility = np.array([.9999, .9999, .9999, .9999, .9998])
    derivative = np.r_[np.array([[-1.]]), np.zeros((4,1)), np.array([[1.]])]
    delta, receipt = geometry.solve(u, scales, np.array([0]), utility, derivative, .00125)
    assert receipt['constraints'] == 5
    assert delta[0] == pytest.approx(.8*.0002)
    assert derivative[-1]@delta <= .8*(1-utility[-1])+1e-12


def test_l1_budget_prevents_the_previous_dense_corner_step():
    u, scales = np.full(12,.5), np.full(12,.25)
    derivative = np.r_[-np.ones((1,12)), np.zeros((2,12))]
    delta, _ = geometry.solve(u, scales, np.arange(12), np.array([.1,.2]), derivative, .00125)
    assert np.abs(delta).sum() == pytest.approx(4*.00125)
    assert (abs(delta) > 1e-12).sum() <= 4


def test_chart_handles_saturated_logits_without_changing_unselected_coordinates():
    x = np.array([-50.,50.,.2])
    u, scales = geometry.chart(x)
    derivative = np.array([[-1.,1.],[0.,0.]])
    indices = np.array([0,1])
    delta, _ = geometry.solve(u, scales, indices, np.array([.5]), derivative, .00125)
    child = geometry.trial(x, u, scales, indices, delta)
    assert np.isfinite(child).all() and child[2] == x[2]
    assert (geometry.chart(child)[0][indices] > 0).all()
    assert (geometry.chart(child)[0][indices] < 1).all()


def test_selection_ties_aliases_and_more_than_eight_sources_are_supported():
    pairs = [(f'laser{i}','power') for i in range(10)]
    pairs += [(('a','mass'),('b','mass'))]+[(f'phase{i}','tuning') for i in range(8)]
    properties = geometry.names(pairs)
    indices = geometry.select(np.ones(len(pairs)), np.ones(len(pairs)), properties)
    assert list(indices[:4]) == [0,1,2,3]
    assert sum(properties[i]=='power' for i in indices) == 4
    assert properties[10] == 'mass'
    assert geometry.names([('mirror','mass')]) == ['mass']  # zero-source chart


def test_strict_chart_margin_rejects_interior_but_out_of_spec_solver_result(monkeypatch):
    fitted = SimpleNamespace(status=0,success=True,message='optimal',x=np.array([5e-10,0.]))
    monkeypatch.setattr(geometry,'linprog',lambda *a,**k:fitted)
    with pytest.raises(RuntimeError,match='declared chart'):
        geometry.solve(np.array([0.]),np.array([.001]),np.array([0]),
                       np.array([.5]),np.array([[-1.],[0.]]),.00125)
    with pytest.raises(ValueError,match='physical interior'):
        geometry.trial(np.array([-50.]),np.array([0.]),np.array([.001]),
                       np.array([0]),np.array([5e-10]))


def test_chart_accepts_declared_boundary_without_clipping():
    u, scales, indices = np.array([0.,1.]), np.array([.001,.001]), np.array([0,1])
    delta = np.array([1e-12/.001, ((1-1e-12)-1)/.001])
    child = geometry.trial(np.array([-50.,50.]),u,scales,indices,delta)
    assert np.array_equal(child,np.log(u+scales*delta)-np.log1p(-(u+scales*delta)))


def test_solver_numerical_failure_is_not_a_silent_native_fallback(monkeypatch):
    monkeypatch.setattr(geometry,'linprog',lambda *a,**k:SimpleNamespace(status=4,success=False,message='numerical error'))
    with pytest.raises(RuntimeError,match='numerical error'):
        geometry.solve(np.array([.5]),np.array([.25]),np.array([0]),np.array([.5]),np.array([[-1.],[0.]]),.00125)


def test_one_operation_can_overrun_soft_target_but_next_cannot_start():
    obj = SimpleNamespace(time_elapsed=0.,budget_exceeded=False)
    budget = Budget(obj,0.)
    def long_operation():
        obj.time_elapsed += 75
        return np.ones(2)
    budget.call('compile_and_execute',long_operation)
    assert budget.operations[0]['actual_seconds'] == 75
    assert budget.operations[0]['overrun_seconds'] == 15
    with pytest.raises(ProbeBudgetExhausted):
        budget.call('must_not_run',lambda:pytest.fail('ran after target'))


def test_cumulative_target_also_blocks_next_operation():
    obj = SimpleNamespace(time_elapsed=0.,budget_exceeded=False)
    budget = Budget(obj,179.)
    budget.call('last',lambda:setattr(obj,'time_elapsed',2.))
    with pytest.raises(ProbeBudgetExhausted):
        budget.call('never',lambda:None)


def test_source_bound_fork_keeps_native_global_correction_and_only_adds_hooks(tmp_path):
    path = Path('run_data/exp092/reference/rank4_compatible.py')
    text = fork_text(path.read_text())
    assert 'CorrectionAge(B, corrected=False)' in text
    assert text.count('self._sg.boundary') == text.count('self._sg.next_update') == 1
    native = source_text(path.read_text(),False)
    assert hashlib.sha256(native.encode()).hexdigest() == 'b142e6dfd1e38d777ea13b9f679d520613f0c7b55b3428ca671b3e76096008b6'
    algorithm = load(path)
    assert algorithm.module.source_fork['fork_sha256'] == hashlib.sha256(text.encode()).hexdigest()
    assert algorithm.phase_log == algorithm.inner.phase_log
    algorithm.set_qualification_mode()
    assert algorithm.get_execution_evidence()['qualification'] is True
    with pytest.raises(ValueError,match='explicit evidence'):
        algorithm.optimize(SimpleNamespace())
    algorithm.set_evidence_directory(tmp_path)
    with pytest.raises(FileExistsError):
        algorithm.optimize(SimpleNamespace())

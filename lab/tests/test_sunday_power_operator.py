"""Shared source-power mechanics at actual scored-call and retained-data boundaries."""
import numpy as np
from scipy.special import expit, logit
from lab.fresh_panel_fu.state_io import load_record
from lab.public_reference.identity import ASSETS
from lab.sunday_power.algorithm import build
from lab.sunday_power.operators import PowerOperator
from lab.sunday_power.validation import validate_power


class AnalyticObjective:
    budget_exceeded = False
    def __init__(self):
        self.time_elapsed, self.eval_count, self.time_steps = 0., 0, []

    def vmap_value_aux(self, x):
        unit = expit(np.asarray(x))
        loss = -2*unit[:, 0]-unit[:, 1]
        powers = dict(hard=unit.sum(axis=1)[:, None],
                      soft=(.1*unit[:, :1]), detector=(.1*unit[:, 1:2]))
        self.eval_count += len(x)
        self.time_elapsed += .01
        self.time_steps.append(self.time_elapsed)
        return loss, dict(is_feasible=unit.sum(axis=1) <= 1., penalty=np.zeros(len(x)),
                          sensitivity_loss=loss, power_values=powers)


def test_shared_source_power_operator_scores_and_validates_real_trial(tmp_path):
    ctx = dict(power=[0, 1], thresholds=dict(hard=1., soft=1., detector=1.))
    obj = AnalyticObjective()
    parent = dict(x=logit([.49, .5]), m=np.zeros(2), v=np.zeros(2), age=np.zeros(2),
                  loss=-1.48, sensitivity=-1.48, utilization=np.array([.99, .049, .05]),
                  slot=0, step=3, seconds=0.)
    child, arrays, record = PowerOperator(ctx, tmp_path).stage(obj, parent, 100.)
    assert arrays == {} and record['ready'] and record['accepted']
    assert child['loss'] < parent['loss'] and child['seconds'] in obj.time_steps
    retained = load_record(tmp_path, record['artifact'])
    validate_power(record, retained, ctx)
    assert obj.eval_count >= 16
    np.testing.assert_array_equal(parent['x'], logit([.49, .5]))


def test_build_uses_exact_submitted_reference_and_default_configuration(tmp_path):
    row = {}
    algorithm = build(ASSETS/'rank4_compatible.py', tmp_path, row, 10, 'A')
    assert algorithm.inner.select_fracs == (.5, .8)
    assert algorithm.inner.deme2_kick_schedule == (.32, .52)
    assert row['algorithm_source']['correction_age_enabled'] == 'mixed'
    assert row['bounded_intervention']['cap_seconds'] == 100.
    assert not row['bounded_intervention']['mechanics']

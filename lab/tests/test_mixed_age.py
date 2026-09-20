"""Fixed heterogeneous correction timing keeps both behaviors within each deme."""
from datetime import datetime
import numpy as np
import pytest
from lab.reset_age.mixed import MixedCorrectionAge as CorrectionAge
from lab.reset_age.protocol import Contract
from lab.reset_age.deadline import require_score_admission


def test_mixed_population_preserves_native_timing_after_partial_and_full_clears():
    state = CorrectionAge(16, 'mixed')
    for step in range(1, 101):
        np.testing.assert_array_equal(state.advance(step), np.full((16, 1), step))
    state.clear('kick', [0, 1, 8, 9], 100, .32)
    expected = np.full((16, 1), 101)
    expected[[0, 8]] = 1
    np.testing.assert_array_equal(state.advance(101), expected)
    state.clear('selection', list(range(16)), 101, .5)
    np.testing.assert_array_equal(state.advance(102), [[1], [102]] * 8)
    assert state.report()['corrected_slots'] == list(range(0, 16, 2))
    with pytest.raises(ValueError, match='16'):
        CorrectionAge(8, 'mixed')


def test_new_campaign_has_fresh_groups_and_preserves_complete_paired_budget():
    rules = Contract('mixed-development')
    assert rules.TOPOLOGIES == (387, 388)
    assert rules.SECONDS == rules.NOMINAL_SECONDS == 14400
    assert rules.seeds(387) == (93301, 93401)
    assert rules.run_methods(387) == ('rank4_mixed_age', 'rank4')
    assert rules.run_methods(388) == ('rank4', 'rank4_mixed_age')
    with pytest.raises(ValueError):
        rules.seeds(1000001)
    require_score_admission('mixed-development', 0,
                            datetime.fromisoformat('2026-09-10T09:00:00+02:00'))
    with pytest.raises(RuntimeError):
        require_score_admission('mixed-development', 0,
                                datetime.fromisoformat('2026-09-10T11:01:00+02:00'))


def test_worker_loads_the_mixed_policy_and_frozen_validator_rejects_wrong_mask():
    from lab.public_reference.worker import load
    from lab.reset_age.analysis import validate_observations
    algorithm, module = load('rank4_mixed_age', 'mixed-development')
    assert module.source_fork['correction_age_enabled'] == 'mixed'
    state = CorrectionAge(16, 'mixed')
    for step in range(1, 402):
        state.advance(step)
        state.observe(np.ones((16, 3)), np.ones((16, 3)), np.ones(16),
                      np.ones(16, bool), .9, step)
        if step in (100, 200, 300):
            state.clear('kick' if step == 100 else 'selection',
                        list(range(16)), step, {100:.32, 200:.5, 300:.8}[step])
    row = dict(age_stage='mixed-development', nominal_seconds=14400,
               stop_seconds=14400, method='rank4_mixed_age',
               correction_age=state.report(), numerical_probe={'passed': True})
    assert validate_observations(row, Contract('mixed-development'))['passed']
    row['correction_age']['corrected_slots'] = list(range(8))
    with pytest.raises(ValueError, match='mixed'):
        validate_observations(row, Contract('mixed-development'))


def test_mixed_batch_uses_new_identity_full_pair_and_absolute_deadline(tmp_path):
    from pathlib import Path
    from lab.reset_age.mlcloud_plan import prepare_plan
    root = Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp109-mixed-development387-test')
    spec = prepare_plan(tmp_path, root, root.name+'-science', 'a'*64, 387,
                        'mixed-development')
    assert spec.gpus == 1 and spec.time_limit == '08:45:00'
    assert spec.experiment == 'EXP-109-reset-age-mixed-development'
    batch = (tmp_path/'job.sbatch').read_text()
    assert '--age-stage mixed-development' in batch
    assert '2026-09-11T07:00:00+02:00' in batch and 'exec timeout' in batch

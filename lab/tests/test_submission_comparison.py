from datetime import datetime
import pytest


def test_submission_pair_keeps_full_budget_and_reverses_method_order():
    from lab.reset_age.protocol import Contract
    from lab.reset_age.deadline import require_score_admission
    rules = Contract('submission-comparison')
    assert rules.run_methods(393) == ('rank4_mixed_age', 'control')
    assert rules.run_methods(394) == ('control', 'rank4_mixed_age')
    assert rules.seeds(393) == (93901, 94001)
    assert rules.seeds(394) == (93902, 94002)
    assert rules.SECONDS == 14400
    assert rules.RANK4_METHODS == ('rank4_mixed_age',)
    with pytest.raises(ValueError):
        rules.run_methods(393, 'control')
    with pytest.raises(RuntimeError):
        require_score_admission('submission-comparison', 0,
                                datetime.fromisoformat('2026-09-10T21:30:01+02:00'))


def development_results(first=.31, second=.33):
    return [dict(topology=t, rows=[dict(method='rank4', loss=.3),
                                   dict(method='rank4_mixed_age', loss=c)])
            for t, c in [(387, first), (388, second)]]


def test_reference_floor_is_distinct_from_superiority_and_rejects_harm():
    from lab.reset_age.submission_admission import decision
    report = decision(development_results())
    assert report['reference_floor_passed']
    assert not report['development_gate_passed']
    assert report['mean_ratio'] == pytest.approx(1.0666666666666667)
    for rows in (development_results(.37, .2), development_results(.34, .34),
                 development_results(float('nan'), .2), development_results()[:1]):
        with pytest.raises(ValueError):
            decision(rows)


def test_old_comparator_loads_exact_algorithm_without_correction_wrapper():
    import hashlib
    from lab.public_reference.worker import load
    from lab.public_reference.identity import ASSETS
    algorithm, module = load('control', 'submission-comparison')
    assert type(algorithm).__name__ == 'MyAlgorithm'
    assert not hasattr(algorithm, 'inner')
    assert hashlib.sha256((ASSETS/'control.py').read_bytes()).hexdigest() == (
        '97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8')
    class ObjectiveBoundary:
        def set_space_mode(self, *args, **kwargs):
            raise RuntimeError('public Objective reached')
    with pytest.raises(RuntimeError, match='public Objective reached'):
        algorithm.optimize(ObjectiveBoundary(), random_seed=93901)


def test_old_result_validates_own_source_and_clock_without_native_observations():
    from test_public_reference import fixture
    from lab.public_reference.analysis import validate
    row, probe = fixture()
    row.update(topology=393, age_stage='submission-comparison', age_arm_index=1,
               nominal_seconds=14400, stop_seconds=14400,
               scoring_started_at='2026-09-10T20:00:00+00:00',
               control_source_sha256='97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8')
    result = validate(row, probe, 's', age_stage='submission-comparison')
    assert result['loss'] == .5
    assert result['method_validation']['exact_submission48']
    assert 'correction_age' not in result
    for field, value in [('control_source_sha256', '0'*64), ('age_arm_index', 0),
                         ('scoring_started_at', '2026-09-11T02:01:00+02:00')]:
        invalid = dict(row, **{field: value})
        with pytest.raises((ValueError, RuntimeError)):
            validate(invalid, probe, 's', age_stage='submission-comparison')


def test_comparison_launch_is_bounded_and_requires_completed_admission(tmp_path, monkeypatch):
    from pathlib import Path
    from lab.reset_age.mlcloud_plan import prepare_plan
    from lab.reset_age import deploy as deployment
    from lab.reset_age.deadline import require_score_admission
    monkeypatch.setattr(deployment, 'ROOT', tmp_path)
    monkeypatch.setattr(deployment, 'require_score_admission', lambda stage, index:
        require_score_admission(stage, index, datetime.fromisoformat('2026-09-10T17:00:00+02:00')))
    def reject_network(*args, **kwargs):
        pytest.fail('missing local admission must never contact a cluster')
    monkeypatch.setattr(deployment, 'ssh', reject_network)
    root=Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp112-submission-comparison393-test')
    spec=prepare_plan(tmp_path,root,root.name+'-science','a'*64,393,'submission-comparison')
    assert spec.gpus==1 and spec.time_limit=='08:45:00'
    assert '--age-stage submission-comparison' in (tmp_path/'job.sbatch').read_text()
    with pytest.raises(FileNotFoundError,match='campaign-freeze'):
        deployment.deploy('submission-comparison',393)


def test_old_submission_gate_requires_breadth_and_material_mean_gain():
    from lab.reset_age.submission_validation import qualification
    def rows(a, b):
        return [dict(topology=t, rows=[dict(method='control', loss=1.),
                      dict(method='rank4_mixed_age', loss=c)]) for t,c in [(393,a),(394,b)]]
    assert qualification(rows(.5,.7))['passed']
    assert not qualification(rows(.1,1.01))['passed']
    assert not qualification(rows(.81,.81))['passed']
    with pytest.raises(ValueError):
        qualification(rows(.5,.7)[:1])


@pytest.mark.parametrize('damage',['missing_group','wrong_source','wrong_job','changed_capture'])
def test_admission_rejects_wrong_prerequisite_before_reading_raw(tmp_path, damage):
    import json, hashlib, copy
    from lab.reset_age.submission_admission import ORIGIN, require_development, require_science
    origin=require_science()
    records=[dict(deployment=copy.deepcopy(origin['deployments'][str(t)]),capture='/absent')
             for t in (387,388)]
    if damage=='missing_group':records.pop()
    if damage=='wrong_source':records[0]['deployment']['source']='0'*64
    if damage=='wrong_job':records[0]['deployment']['science_job_id']='999'
    p=tmp_path/'capture.json';p.write_text(json.dumps(records));digest=hashlib.sha256(p.read_bytes()).hexdigest()
    if damage=='changed_capture':digest='0'*64
    with pytest.raises(ValueError):require_development(p,digest)


def test_pair_accepts_different_method_starts_but_rejects_runtime_drift():
    import copy
    import numpy as np
    from test_public_reference import fixture
    from lab.reset_age.mixed import MixedCorrectionAge
    from lab.reset_age.submission_validation import compare_pair
    from lab.public_reference.analysis import validate
    old, probe=fixture()
    old.update(topology=393,age_stage='submission-comparison',age_arm_index=1,
               nominal_seconds=14400,stop_seconds=14400,
               scoring_started_at='2026-09-10T20:00:00+00:00',
               control_source_sha256='97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8')
    candidate=copy.deepcopy(old)
    candidate.update(method='rank4_mixed_age',age_arm_index=0,
                     scoring_started_at='2026-09-10T16:00:00+00:00',
                     numerical_probe={'passed':True},phase_log=['donor dist=6'],
                     submission_package={'validation':{'passed':True}})
    state=MixedCorrectionAge(16,'mixed')
    for step in range(1,332):
        state.advance(step)
        state.observe(np.ones((16,3)),np.ones((16,3)),np.ones(16),np.ones(16,bool),.9,14000)
        if step==10:state.clear('kick',[8,10],step,.32)
        if step in (120,230):state.clear('selection',range(16),step,.5 if step==120 else .8)
    candidate['correction_age']=state.report()
    assert validate(candidate,probe,'s',age_stage='submission-comparison')['method_validation']['passed']
    rows={'control':old,'rank4_mixed_age':candidate}
    assert compare_pair(rows)['method_internal_initial_states_equal'] is False
    damaged=copy.deepcopy(rows);damaged['control']['runtime']={'fingerprint':'different'}
    with pytest.raises(ValueError,match='runtime'):
        compare_pair(damaged)

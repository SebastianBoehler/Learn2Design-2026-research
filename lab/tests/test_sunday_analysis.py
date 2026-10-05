"""Unequal-repeat estimands, incomplete evidence and the diagnostic boundary."""
import json
import pytest

from lab.analysis.sunday_power import markdown, summarize
from lab.analysis.sunday_attempts import load_attempts, select_logical_attempts

CONTROLS = {0: .1, 1: .2, 2: .3, 3: .4}


def arm(case, repeat, delta, status='valid', method='A'):
    return dict(index=case+4*repeat, case_id=case, repeat=repeat, method=method,
                status=status, loss=None if delta is None else CONTROLS[case]+delta)


def test_unequal_repeats_are_not_pooled_as_independent_cases():
    rows = [arm(0, 0, -.2), arm(1, 0, -.1), arm(2, 0, 0), arm(3, 0, .1),
            arm(2, 1, -.4), arm(3, 1, .3)]
    result = summarize(rows, CONTROLS)
    assert result['A_aggregate']['equal_case_mean_delta'] == pytest.approx(-.075)
    assert result['A_aggregate']['equal_case_mean_loss'] == pytest.approx(.175)
    assert result['A_panels'][0]['mean_delta_vs_s'] == pytest.approx(-.05)
    assert result['A_panels'][1]['missing_cases'] == [0, 1]
    assert result['A_panels'][1]['mean_delta_vs_s'] is None
    assert result['advancement_diagnostic']['status'] == 'pending'


def test_scientifically_valid_failed_allocation_counts_failed_partial_endpoint_does_not():
    rows = [arm(0, 0, -.05, status='scientifically_valid_failed_allocation'),
            arm(1, 0, -100., status='failed'), arm(2, 0, None, status='pending'),
            arm(3, 0, None, status='missing')]
    result = summarize(rows, CONTROLS)
    assert [r['status'] for r in result['arms']] == [
        'scientifically_valid_failed_allocation', 'failed', 'pending', 'missing']
    assert result['arms'][0]['delta_vs_s'] == pytest.approx(-.05)
    assert result['arms'][1]['loss'] is None and result['arms'][1]['delta_vs_s'] is None
    assert result['A_panels'][0]['missing_cases'] == [1, 2, 3]
    assert result['A_aggregate']['equal_case_mean_delta'] is None
    assert result['advancement_diagnostic']['status'] == 'pending'


def test_missing_repeat_does_not_erase_valid_case_but_keeps_advancement_pending():
    rows = [arm(case, 0, -.04) for case in range(4)]
    rows += [arm(0, 1, -.02), arm(1, 1, -.02), arm(2, 1, -9., status='failed'),
             arm(3, 1, None, status='pending')]
    result = summarize(rows, CONTROLS)
    assert result['A_aggregate']['equal_case_mean_delta'] == pytest.approx(-.035)
    assert result['A_aggregate']['incomplete_repeats']
    assert result['A_panels'][1]['missing_cases'] == [2, 3]
    assert result['advancement_diagnostic']['status'] == 'pending'


@pytest.mark.parametrize('first,second,expected', [(-.04, -.02, 'met'),
    (-.03, .002, 'not_met'), (-.001, -.002, 'not_met')])
def test_two_panel_agreement_and_practical_margin_are_both_required(first, second, expected):
    rows = [arm(case, repeat, delta) for repeat, delta in enumerate((first, second)) for case in range(4)]
    result = summarize(rows, CONTROLS)
    assert result['advancement_diagnostic']['status'] == expected
    assert not result['advancement_diagnostic']['submission_authorized']
    assert all(panel['complete'] for panel in result['A_panels'])


def test_arbitrarily_good_b_stress_pair_cannot_fill_missing_a_repeats_or_promote():
    rows = [arm(case, 0, -.01) for case in range(4)]
    rows += [arm(2, 1, -.02), arm(3, 1, -.02), arm(2, 0, -1., method='B'), arm(3, 0, -2., method='B')]
    result = summarize(rows, CONTROLS)
    assert result['B_stress']['mean_delta_vs_s'] == pytest.approx(-1.5)
    assert result['B_stress']['complete_pair']
    assert result['A_aggregate']['equal_case_mean_delta'] == pytest.approx(-.0125)
    assert result['advancement_diagnostic']['status'] == 'pending'
    report = markdown(dict(source='frozen-source', **result))
    assert 'missing valid cases [0, 1]' in report
    assert 'cannot qualify a submission' in report
    assert 'does not authorize promotion' in report


def test_duplicate_repeat_or_nonfinite_valid_endpoint_is_rejected():
    with pytest.raises(ValueError, match='duplicate'):
        summarize([arm(0, 0, -.1), arm(0, 0, -.2)], CONTROLS)
    with pytest.raises(ValueError, match='nonfinite'):
        summarize([arm(0, 0, float('nan'))], CONTROLS)


def test_no_decision_or_results_has_no_invented_performance_estimate():
    result = summarize([], CONTROLS)
    assert result['arms'] == []
    assert result['A_aggregate']['equal_case_mean_delta'] is None
    assert all(panel['missing_cases'] == [0, 1, 2, 3] for panel in result['A_panels'])
    assert result['B_stress']['mean_delta_vs_s'] is None


def test_pending_replacement_preserves_failure_and_supplies_no_logical_endpoint():
    old = dict(arm(2, 0, None, status='failed'), attempt='original', job_id='old')
    new = dict(arm(2, 0, None, status='pending'), attempt='replacement', job_id='new')
    result = summarize(select_logical_attempts([[old, new]]), CONTROLS)
    row = result['arms'][0]
    assert row['status'] == 'pending' and row['loss'] is None
    assert row['active_attempt'] == 'replacement'
    assert [(a['job_id'], a['status']) for a in row['attempts']] == [('old', 'failed'), ('new', 'pending')]
    assert result['A_cases'][2]['valid_repeats'] == []
    report = markdown(dict(source='frozen', **result))
    assert 'original job old: failed' in report and 'replacement job new: pending' in report


def test_replacement_is_one_endpoint_and_never_best_attempt_selection():
    old = dict(arm(2, 0, -.5), attempt='original', job_id='old')
    new = dict(arm(2, 0, -.02), attempt='replacement', job_id='new')
    rows = select_logical_attempts([[old, new]])
    result = summarize(rows, CONTROLS)
    assert result['arms'][0]['delta_vs_s'] == pytest.approx(-.02)
    assert result['A_cases'][2]['valid_repeats'] == [0]
    assert result['A_cases'][2]['mean_loss'] == pytest.approx(.28)
    assert result['arms'][0]['attempts'][0]['delta_vs_s'] == pytest.approx(-.5)


def replacement_fixture(tmp_path):
    def write(path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value))
    run = tmp_path/'campaign'
    plan = run/'replacement-plan'
    jobs = {'arm-2': 'old2', 'arm-6': 'old6'}
    original = dict(source='source', jobs=jobs)
    cases = [dict(index=2, method='A', case_id=2, repeat=0), dict(index=6, method='A', case_id=0, repeat=1)]
    decision = dict(source='source', assignments=cases)
    auth = dict(approved=True, source='source', logical_indices=[2, 6], replaces=jobs)
    write(plan/'authorization.json', auth)
    write(plan/'deployment.json', dict(source='source', jobs={'arm-2': 'new2'}, local_root=str(plan)))
    write(plan/'plan.json', dict(source='source', archive_sha256='archive', logical_indices=[2, 6], replaces=jobs))
    write(plan/'decision.json', decision)
    for case in cases:
        key = f'arm-{case["index"]}'
        stage = run/'retained'/'stages'/key
        stage.mkdir(parents=True)
        write(run/f'retention-{key}.json', dict(source='source', job_id=jobs[key], key=key,
            accounting=dict(job_id=jobs[key], state='FAILED', exit_code='1:0',
                cluster='galvani', user='gfh527', account='gehler'), status='failed_allocation_retained',
            stage_directory=str(stage), stage_files={}, raw_directory=None, raw_files={}))
    return run, original, decision, auth, write


def test_only_explicitly_registered_replacement_job_supersedes_original(tmp_path):
    run, original, decision, _, _ = replacement_fixture(tmp_path)
    groups, proof = load_attempts(run, original, decision, 'archive')
    rows = select_logical_attempts(groups)
    assert rows[0]['job_id'] == 'new2' and rows[0]['status'] == 'pending'
    assert rows[0]['attempts'][0]['job_id'] == 'old2' and rows[0]['attempts'][0]['status'] == 'failed'
    assert rows[1]['job_id'] == 'old6' and len(rows[1]['attempts']) == 1
    assert proof['registered_jobs'] == {'arm-2': 'new2'}


@pytest.mark.parametrize('change', [dict(approved=False), dict(source='other'),
    dict(logical_indices=[2, 7]), dict(replaces={'arm-2': 'wrong', 'arm-6': 'old6'})])
def test_unapproved_or_mismatched_replacement_registration_is_rejected(tmp_path, change):
    run, original, decision, auth, write = replacement_fixture(tmp_path)
    write(run/'replacement-plan/authorization.json', dict(auth, **change))
    with pytest.raises(ValueError, match='replacement source, authorization'):
        load_attempts(run, original, decision, 'archive')


def test_replacement_terminal_receipt_cannot_claim_another_job(tmp_path):
    run, original, decision, _, write = replacement_fixture(tmp_path)
    original_receipt = json.loads((run/'retention-arm-2.json').read_text())
    write(run/'replacement-plan/retention-arm-2.json', original_receipt)
    with pytest.raises(ValueError, match='terminal receipt identity differs'):
        load_attempts(run, original, decision, 'archive')

"""Local reporting gates tested with retained scientific raw; never Objective calls."""
import copy
import importlib.util
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

REPO = Path(__file__).resolve().parents[2]
OLD = REPO / 'run_data/round3-preparation-20260929/campaign-galvani-independent'
SCRIPT = REPO / 'run_data/overnight-20260930/report-paired.py'
if not SCRIPT.exists() or not (OLD / 'results/F2-N/trace.json').exists():
    pytest.skip('local paired-report tests require the ignored script and retained full raw', allow_module_level=True)
spec = importlib.util.spec_from_file_location('overnight_paired_report', SCRIPT)
report = importlib.util.module_from_spec(spec)
spec.loader.exec_module(report)


@pytest.fixture
def retained():
    assignment = report.read(OLD / 'assignments/F2-N.json')
    receipt = report.read(OLD / 'retained/lanes/N/driver/F2-N.validation.json')
    validator = report.load(OLD / 'repo/lab/round3_campaign/validation.py')
    return assignment, receipt, validator


def test_existing_full_raw_reproduces_exact_receipt_without_objective(retained):
    assignment, receipt, validator = retained
    result, runtime, trace = report.admit(OLD, assignment, validator, receipt, receipt['source_sha256'])
    assert result['endpoint'] == receipt['endpoint']
    assert runtime['runtime_compatibility_sha256'] == receipt['runtime_compatibility_sha256']
    assert report.curve(trace)[-1][1] == result['endpoint']['score']


@pytest.mark.parametrize('field,value', [('method', 'NR'), ('source_sha256', 'different-source'),
                                       ('zip_sha256', 'different-package'), ('arm', 'O1-N')])
def test_receipt_identity_is_independent_of_scalar_endpoint(retained, field, value):
    assignment, receipt, validator = retained
    changed = dict(receipt, **{field: value})
    with pytest.raises(ValueError, match='receipt identity'):
        report.admit(OLD, assignment, validator, changed, receipt['source_sha256'])


def test_nominal_short_prefix_cannot_enter_four_hour_panel(retained):
    assignment, receipt, validator = retained
    with pytest.raises(ValueError, match='four-hour'):
        report.admit(OLD, dict(assignment, stop_seconds=600), validator, receipt, receipt['source_sha256'])


@pytest.mark.parametrize('status,score', [('missing_organizer_baseline', None),
                                       ('nonfinite_feasible', None), ('feasible', None),
                                       ('feasible', math.inf), ('feasible', True)])
def test_validated_complete_lifecycle_does_not_impute_unresolved_score(retained, status, score):
    assignment, receipt, validator = retained
    changed = copy.deepcopy(receipt)
    changed['endpoint'].update(status=status, score=score)
    with pytest.raises(ValueError, match='no finite feasible endpoint'):
        report.admit(OLD, assignment, validator, changed, receipt['source_sha256'])


def test_finite_endpoint_must_still_reconstruct_from_raw(retained):
    assignment, receipt, validator = retained
    changed = copy.deepcopy(receipt)
    changed['endpoint']['score'] += .1
    with pytest.raises(ValueError, match='did not reproduce'):
        report.admit(OLD, assignment, validator, changed, receipt['source_sha256'])


def test_three_base_mean_harms_and_missing_score_preserve_denominator():
    # Historical endpoints exercise arithmetic only; never relabeled as tonight's evidence.
    losses = [report.read(OLD / f'results/{case}/result.json')['endpoint']['score']
              for case in ('F1-N', 'F1-R', 'F2-N')]
    arms = {f'{case}-{method}': dict(status='admitted', score=losses[i], base_hash=f'base{i}')
            for i, case in enumerate(report.CASES) for method in report.METHODS}
    arms['O1-NR']['score'] = losses[1]
    full = report.paired(arms)
    delta = losses[1] - losses[0]
    assert full['delta_NR_minus_N'] == pytest.approx(delta / 3)
    assert full['harms'] == 1
    assert full['leave_one_base_out']['O1'] == 0
    assert full['leave_one_base_out']['O2'] == pytest.approx(delta / 2)
    arms['O2-NR']['score'] = None
    missing = report.paired(arms)
    assert not missing['complete'] and missing['paired_bases'] == 2
    assert missing['N_mean'] is missing['NR_mean'] is missing['delta_NR_minus_N'] is None
    assert missing['leave_one_base_out'] is None and missing['missing_cases'] == ['O2']


def test_curve_horizon_and_svg_with_real_trace(retained):
    assignment, receipt, validator = retained
    _, _, trace = report.admit(OLD, assignment, validator, receipt, receipt['source_sha256'])
    points = report.curve(trace)
    assert all(seconds <= 14400 for seconds, _ in points)
    assert all(a[1] >= b[1] for a, b in zip(points, points[1:]))
    ET.fromstring(report.svg({'O1-N': points}))


def test_initial_failed_source_cannot_be_substituted():
    with pytest.raises(ValueError, match='exact approved corrected source'):
        report.contract(REPO / 'run_data/overnight-20260930/campaign-galvani-independent')


def test_historical_full_result_cannot_substitute_for_exact_new_lane(retained):
    assignment, receipt, _ = retained
    runtime = report.read(OLD / 'results/F2-N/runtime.json')
    with pytest.raises(ValueError, match='source-bound lane job'):
        report.lane_identity(OLD, assignment, runtime, receipt)

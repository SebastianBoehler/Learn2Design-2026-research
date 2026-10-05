"""ULP-tolerant recomputation must still reject substantive scientific changes."""
import numpy as np
import pytest
from lab.night_refine.validation import reconstructed, validate_power
from lab.tests.test_sunday_power_operator import AnalyticObjective
from lab.sunday_power.operators import PowerOperator
from lab.fresh_panel_fu.state_io import load_record
from scipy.special import logit


def test_two_ulp_reconstruction_is_accepted_but_wrong_coordinate_is_rejected():
    expected = np.array([.1, .5, -15.])
    actual = np.nextafter(np.nextafter(expected, np.inf), np.inf)
    reconstructed(actual, expected)
    with pytest.raises(AssertionError):
        reconstructed(expected+1e-10, expected)


def test_actual_power_arrays_validate_and_wrong_loss_fails(tmp_path):
    ctx = dict(power=[0, 1], thresholds=dict(hard=1., soft=1., detector=1.))
    parent = dict(x=logit([.49, .5]), m=np.zeros(2), v=np.zeros(2), age=np.zeros(2),
        loss=-1.48, sensitivity=-1.48, utilization=np.array([.99,.049,.05]), slot=0, step=1, seconds=0.)
    child, _, row = PowerOperator(ctx, tmp_path).stage(AnalyticObjective(), parent, 100.)
    arrays = load_record(tmp_path, row['artifact'])
    validate_power(row, arrays, ctx)
    arrays['trial_loss'][8*row['selected_trial']] = 10.
    with pytest.raises(ValueError):
        validate_power(row, arrays, ctx)

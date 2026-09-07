"""Selection ablation preserves the native recipe and failure gates."""
from pathlib import Path
import pytest
from lab.public_reference import protocol
from lab.public_reference.analysis import validate
from lab.public_reference.mlcloud_plan import prepare_plan
from lab.tests.test_public_reference import fixture


def test_native_configuration_changes_only_selection():
    from lab.public_reference.worker import load
    native, _ = load('rank4')
    current, _ = load('rank4_current_selection')
    assert {k for k in vars(native) if vars(native)[k] != vars(current)[k]} == {'select_rule'}
    assert native.select_rule == 'extrap' and current.select_rule == 'current'
    assert current.lr_final_frac == .1


@pytest.mark.parametrize('topology', [377, 379, 380])
def test_selection_arm_budget_and_registration(tmp_path, topology):
    spec = prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-selection'),
                        'exp092-selection-science', 'a'*64, topology, method='rank4_current_selection')
    assert spec.time_limit == '05:00:00' and spec.gpus == 1
    assert 'rank4_current_selection' not in protocol.ORDERS[topology]


def test_selection_retains_donor_failure_gate():
    row, probe = fixture()
    row.update(method='rank4_current_selection', phase_log=['donor dist=6', 'warmstart_failed: error'])
    with pytest.raises(ValueError, match='mechanism failure'):
        validate(row, probe, 's')


def test_selection_rejects_unregistered_topology(tmp_path):
    with pytest.raises(ValueError, match='unregistered method'):
        prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-selection'),
                     'exp092-selection-science', 'a'*64, 381, method='rank4_current_selection')

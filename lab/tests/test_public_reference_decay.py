"""The decay ablation changes one native setting and retains scientific gates."""
from pathlib import Path
import pytest
from lab.public_reference import protocol
from lab.public_reference.mlcloud_plan import prepare_plan
from lab.public_reference.analysis import validate
from lab.tests.test_public_reference import fixture


def test_native_configuration_changes_only_decay():
    from lab.public_reference.worker import load
    reference, _ = load('rank4')
    fixed, _ = load('rank4_fixed_lr')
    assert {k for k in vars(reference) if vars(reference)[k] != vars(fixed)[k]} == {'lr_final_frac'}
    assert reference.lr_final_frac == .1 and fixed.lr_final_frac == 1.
    assert reference.lr == fixed.lr == .2


@pytest.mark.parametrize('topology,seeds', [(377, (92101, 92201)), (379, (92103, 92203))])
def test_single_fixed_arm_preserves_historical_defaults(tmp_path, topology, seeds):
    spec = prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-decay'),
                        'exp092-decay-science', 'a'*64, topology, method='rank4_fixed_lr')
    assert spec.time_limit == '05:00:00' and spec.gpus == 1
    assert protocol.seeds(topology) == seeds
    assert 'rank4_fixed_lr' not in protocol.ORDERS[topology]
    assert '--method rank4_fixed_lr' in (tmp_path/'job.sbatch').read_text()


def test_fixed_arm_cannot_drop_donor_failure_gate():
    row, probe = fixture();row.update(method='rank4_fixed_lr', phase_log=['donor dist=6', 'warmstart_failed: error'])
    with pytest.raises(ValueError, match='mechanism failure'):
        validate(row, probe, 's')

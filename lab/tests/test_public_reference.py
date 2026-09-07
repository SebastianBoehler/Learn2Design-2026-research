"""Scientific count/clock corruption and launch isolation regressions."""
import copy
from pathlib import Path
import pytest
from lab.public_reference.analysis import validate
from lab.public_reference.mlcloud_plan import prepare_plan
from lab.public_reference import protocol


def fixture():
    probe = {'identity': {'base_hash': 'base'}, 'runtime': {'fingerprint': 'runtime'}}
    row = dict(status='success', source='s', topology=377, method='control', **probe,
               parent_gate={'gpu_context_absent': True}, entry_eval_count=0,
               eval_count=4, scored_seconds=14400, wall_seconds=14500,
               trace=[dict(seconds=3000, losses=[2., -2.], feasible=[True, False]),
                      dict(seconds=14000, losses=[1., .5], feasible=[True, True])])
    return row, probe


def test_reconstruct_feasibility_and_checkpoints():
    row, probe = fixture()
    v = validate(row, probe, 's')
    assert v['loss'] == .5 and v['checkpoints'] == {'3600': 2., '7200': 2., '14400': .5}


@pytest.mark.parametrize('field,value', [('eval_count', 2), ('scored_seconds', 8000),
                                        ('entry_eval_count', 1), ('wall_seconds', 17000)])
def test_reject_corrupted_execution(field, value):
    row, probe = fixture(); row[field] = value
    with pytest.raises(ValueError): validate(row, probe, 's')


def test_rank4_cannot_silently_drop_corpus():
    row, probe = fixture();row.update(method='rank4', phase_log=['warmstart_failed: error'])
    with pytest.raises(ValueError): validate(row, probe, 's')


def test_native_safety_stop_is_retained():
    row, probe = fixture();row['scored_seconds'] = 14398
    assert validate(row, probe, 's')['loss'] == .5


RECOVERED_OOM = ("screen warm failed, fallback JaxRuntimeError("
                 "'RESOURCE_EXHAUSTED: Out of memory while trying to allocate 48.17GiB.')")


def test_exact_exp092_recovered_screen_warmup_is_not_mechanism_failure():
    row, probe = fixture()
    row.update(method='rank4', phase_log=['chunk_size=8', RECOVERED_OOM,
               'donor dist=6 loss=0.373 fill=0.97 topo=HGAFBCHFB-SSSSLSLSSDLL',
               'warmstart_built_in=0.7s'])
    assert validate(row, probe, 's')['loss'] == .5
    row['status'] = 'failed'
    with pytest.raises(ValueError):
        validate(row, probe, 's')


@pytest.mark.parametrize('message', ['index_load_failed: error', 'warmstart_failed: error',
    'resume_probe_failed: error', 'resume_failed: error', 'ckpt_failed: error',
    'polish_failed: error', 'unknown mechanism failed', 'screen warm failed without recovery'])
def test_recovery_does_not_hide_other_failures(message):
    row, probe = fixture()
    row.update(method='rank4', phase_log=[RECOVERED_OOM, 'donor dist=6', message])
    with pytest.raises(ValueError, match='mechanism failure'):
        validate(row, probe, 's')


def test_allocation_is_one_gpu_with_three_full_arms(tmp_path):
    s = prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-test'),
                     'exp092-test-science', 'a'*64, 377)
    assert s.gpus == 1 and s.time_limit == '13:00:00'
    script = (tmp_path/'job.sbatch').read_text()
    assert '--topology 377' in script and 'lab.public_reference.runner' in script
    assert sum(len(protocol.ORDERS[t]) for t in (377, 378)) * protocol.SECONDS == 86400


def test_single_arm_plan_keeps_full_budget_and_limits_allocation(tmp_path):
    spec = prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-one'),
                        'exp092-one-science', 'a'*64, 378, method='rank4')
    assert spec.time_limit == '05:00:00' and spec.gpus == 1
    batch = (tmp_path/'job.sbatch').read_text()
    assert '--method rank4' in batch and '--topology 378' in batch
    assert protocol.SECONDS == 14400 and protocol.seeds(378) == (92102, 92202)


@pytest.mark.parametrize('topology,order,seeds', [
    (381, ('rank4', 'control'), (92105, 92205)),
    (382, ('control', 'rank4'), (92106, 92206)),
])
def test_fresh_pair_has_reversed_order_and_nine_hour_cap(tmp_path, topology, order, seeds):
    spec = prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-pair'),
                        'exp092-pair-science', 'a'*64, topology)
    assert spec.gpus == 1 and spec.time_limit == '09:00:00'
    assert protocol.ORDERS[topology] == order and protocol.seeds(topology) == seeds
    assert protocol.SECONDS * len(order) == 28800

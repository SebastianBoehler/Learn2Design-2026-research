"""Frozen measured-case panel and no-requeue, dependent one-GPU plans."""
import hashlib
import json
from pathlib import Path

import pytest

from lab.overnight_wave import protocol
from lab.overnight_wave.deploy import validate_plan
from lab.overnight_wave.plan import prepare, smoke_plan
from lab.second_wave.dependency import attach, parent


def test_three_serial_lanes_use_only_previously_measured_cases():
    cases = [protocol.assignment(i) for i in range(9)]
    assert [[cases[w * 3 + lane]['topology_seed'] for lane in range(3)]
            for w in range(3)] == [[426] * 3, [425] * 3, [423] * 3]
    assert [cases[i]['method'] for i in range(3)] == list(protocol.METHODS)
    assert {c['optimizer_seed'] for c in cases if c['topology_seed'] == 426} == {200108}
    assert [protocol.assignment(i, pilot=True)['method'] for i in protocol.PILOTS] == [
        'MEMORY', 'NATIVE_TWIN']
    with pytest.raises(ValueError):
        protocol.assignment(0, pilot=True)
    with pytest.raises(ValueError):
        protocol.assignment(9)


def test_public_base_and_control_receipts_match_frozen_panel():
    prior = json.loads((protocol.HERE / 'prior.json').read_text())
    ledger = protocol.ROOT / prior['controls_path']
    assert hashlib.sha256(ledger.read_bytes()).hexdigest() == prior['controls_sha256']
    rows = [r for r in json.loads(ledger.read_text())['controls']
            if r['topology_seed'] in protocol.CASES]
    assert len(rows) == prior['controls_count'] == 8
    for row in rows:
        assert row['base_hash'] == protocol.CASES[row['topology_seed']][2]
        assert hashlib.sha256((protocol.ROOT / row['result_path']).read_bytes()).hexdigest() == row['result_sha256']


def test_full_plan_is_one_gpu_nonrequeue_and_exactly_dependent(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/test-overnight')
    source = '3' * 64
    target = tmp_path / 'control'
    spec = prepare(target, remote, 'overnight-test-arm-3', source,
                   '/bin/python3', 3)
    predecessor = dict(job_id='2912482', cluster='galvani', user='gfh527',
                       account='gehler', job_name='registered-pilot')
    attached = attach(target, spec, parent(predecessor, 'afterok'))
    validate_plan(target, attached, source, parent(predecessor, 'afterok'), 'arm')
    batch = (target / 'job.sbatch').read_text()
    assert '#SBATCH --no-requeue' in batch
    assert '#SBATCH --dependency=afterok:2912482' in batch
    assert 'lab.overnight_wave.coordinator' in batch
    with pytest.raises(ValueError, match='predecessor'):
        validate_plan(target, attached, source,
                      parent({**predecessor, 'job_id': '2912483'}, 'afterok'), 'arm')


def test_dependent_smoke_controller_outlives_overnight_chain(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/test-overnight')
    source = '3' * 64
    target = tmp_path / 'control'
    spec = smoke_plan(target, task_id='overnight-test-smoke',
        submission_nonce='overnight-test-smoke', cluster='galvani',
        user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
        remote_campaign=remote / 'arm-smoke-3', remote_root=remote / 'repo',
        remote_python='/usr/bin/python3', source_sha256=source)
    predecessor = dict(job_id='2912482', cluster='galvani', user='gfh527',
                       account='gehler', job_name='registered-pilot')
    attached = attach(target, spec, parent(predecessor, 'afterok'))
    validate_plan(target, attached, source, parent(predecessor, 'afterok'), 'smoke')
    assert attached.controller_timeout_seconds == 86400

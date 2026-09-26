"""The next-wave dependency must release only after its exact predecessor."""
import json
from pathlib import Path

import pytest

from lab.second_wave.dependency import attach, parent
from lab.second_wave.deploy import authorized, predecessor, validate_plan
from lab.second_wave.plan import prepare, smoke_plan
from lab.second_wave.protocol import METHODS, PARENTS, assignment


def test_registered_case_and_exact_running_predecessors():
    assert tuple(assignment(i)['method'] for i in range(3)) == METHODS
    assert all(assignment(i)['topology_seed'] == 426 for i in range(3))
    assert [predecessor(i)['job_id'] for i in range(3)] == list(PARENTS)
    assert authorized()['parent_dependency_kind'] == 'afterany'
    with pytest.raises(ValueError, match='unregistered'):
        assignment(3)


def test_one_lane_serial_pilot_and_science_chain(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/schedule-test')
    previous = predecessor(0)
    for stage in ('pilot-smoke', 'pilot', 'science-smoke', 'lane'):
        target = tmp_path/stage/'control'
        name = 'second-wave-schedule-'+stage
        if stage.endswith('smoke'):
            spec = smoke_plan(target, task_id=name, submission_nonce=name,
                cluster='galvani', user='gfh527', account='gehler',
                partition='a100-galvani', qos='normal', remote_campaign=remote/stage,
                remote_root=remote/'repo', remote_python='/usr/bin/python3',
                source_sha256='a'*64)
        else:
            spec = prepare(target, remote, name, 'a'*64, '/usr/bin/python3',
                           0, pilot=(stage == 'pilot'))
        prerequisite = parent(previous, 'afterany' if stage == 'pilot-smoke' else 'afterok')
        spec = attach(target, spec, prerequisite)
        validate_plan(target, spec, 'a'*64, prerequisite,
                      'smoke' if stage.endswith('smoke') else stage)
        assert json.loads((target/'prerequisite.json').read_text()) == prerequisite
        previous = dict(job_id='2912400', cluster='galvani', user='gfh527',
                        account='gehler', job_name=name)


def test_reject_dependency_drift(tmp_path):
    target = tmp_path/'control'
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/schedule-test')
    spec = smoke_plan(target, task_id='schedule-smoke',
        submission_nonce='schedule-smoke', cluster='galvani', user='gfh527',
        account='gehler', partition='a100-galvani', qos='normal',
        remote_campaign=remote/'smoke', remote_root=remote/'repo',
        remote_python='/usr/bin/python3', source_sha256='a'*64)
    prereq = parent(predecessor(0), 'afterany')
    spec = attach(target, spec, prereq)
    wrong = dict(prereq, job_id='1')
    with pytest.raises(ValueError, match='predecessor'):
        validate_plan(target, spec, 'a'*64, wrong, 'smoke')

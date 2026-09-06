from types import SimpleNamespace
import pytest
from lab.public_reference.night_queue import DependentScheduler


def scheduler(dependency, state='RUNNING', exit_code='0:0', kind='afterany'):
    calls=[]
    def command(argv, stdin):
        calls.append(argv)
        return 'Dependency='+dependency
    p=dict(kind=kind,job_id='123',cluster='galvani',user='gfh527',account='gehler',job_name='prior')
    s=DependentScheduler(p,command=command)
    identity={k:v for k,v in p.items() if k!='kind'}
    s.accounting=lambda _:SimpleNamespace(**identity,state=state,exit_code=exit_code)
    return s,calls


def test_dependency_releases_only_after_readback():
    s,c=scheduler('afterany:123(unfulfilled)');s.release('456')
    assert c[-1]==['scontrol','release','456']


@pytest.mark.parametrize('dep',['(null)','afterany:999(unfulfilled)','afterok:123(unfulfilled)',''])
def test_missing_or_changed_dependency_never_releases(dep):
    s,c=scheduler(dep)
    with pytest.raises(ValueError):s.release('456')
    assert not any(a[:2]==['scontrol','release'] for a in c)


def test_cleared_dependency_requires_terminal_predecessor():
    s,c=scheduler('(null)',state='FAILED',exit_code='1:0');s.release('456')
    assert c[-1]==['scontrol','release','456']


def test_smoke_failure_cannot_satisfy_afterok():
    s,c=scheduler('(null)',state='FAILED',exit_code='1:0',kind='afterok')
    with pytest.raises(ValueError):s.release('456')


def test_predecessor_identity_rejected():
    s,c=scheduler('afterany:123(unfulfilled)');s.prerequisite['user']='another-user'
    with pytest.raises(ValueError):s.release('456')


def test_batch_dependency_cannot_be_omitted():
    s,c=scheduler('afterany:123(unfulfilled)')
    with pytest.raises(ValueError):s.submit_held(None,b'#!/bin/bash\n')
    assert not c

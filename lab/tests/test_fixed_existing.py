"""Single-arm historical comparator guards and finite resource graph."""
from copy import deepcopy
from datetime import timedelta
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
from lab.fixed_existing.protocol import assignment,enough_time,DEADLINE,RESERVATION_HOURS
from lab.fixed_existing.baseline import identity,guard_screen,comparison
from lab.fixed_existing.plan import prepare
from lab.reset_age.transport import dependent_plan


def test_one_matched_arm_budget_deadline():
    assert assignment(0)==dict(index=0,method='U',topology_seed=420,optimizer_seed=200102,proposal_seed=201102,seconds=14400)
    for bad in (1,-1,True):
        with pytest.raises(ValueError):assignment(bad)
    assert RESERVATION_HOURS==4+40/60
    assert enough_time(DEADLINE-timedelta(hours=4,minutes=30))
    assert not enough_time(DEADLINE-timedelta(hours=4,minutes=29))


def test_exact_script_and_dependency(tmp_path):
    s=prepare(tmp_path/'control',Path('/mnt/lustre/work/gehler/gfh527/learn2design/test'),'test','a'*64,'/usr/bin/python3')
    s=dependent_plan(tmp_path/'control',s,dict(kind='afterok',job_id='123',cluster='galvani',user='gfh527',account='gehler',job_name='smoke'))
    b=(tmp_path/'control/job.sbatch').read_bytes()
    assert s.time_limit=='04:35:00' and s.gpus==1
    assert b'--dependency=afterok:123' in b and b'--deadline=2026-09-22T10:00:00' in b
    assert b'lab.fixed_existing.coordinator' in b and b'--lane' not in b
    assert s.script_sha256==hashlib.sha256(b).hexdigest()


def test_historical_pool_and_fork_guards_preserve_screen_return():
    b=json.loads(Path('lab/fixed_existing/prior.json').read_text())
    row=dict(identity=deepcopy(b['identity']),algorithm_source=deepcopy(b['algorithm_source']),initial_screen=dict(arrays=deepcopy(b['initial_screen_arrays'])),loss=b['loss']-.03)
    identity(row['identity'],b)
    alg=SimpleNamespace(_screen_once=lambda:('points','loss','feasible'))
    guard_screen(alg,row,b)
    assert alg._screen_once()==('points','loss','feasible')
    assert comparison(row,b)['fixed_minus_native']==pytest.approx(-.03)
    row['initial_screen']['arrays']={}
    with pytest.raises(ValueError):alg._screen_once()
    with pytest.raises(ValueError):comparison(row,b)
    with pytest.raises(ValueError):identity({},b)
    row['algorithm_source']={}
    with pytest.raises(ValueError):guard_screen(alg,row,b)


def test_validator_and_native_factory_unchanged():
    assert Path('lab/fixed_existing/validate.py').read_bytes()==Path('lab/fixed_replication/validate.py').read_bytes()
    assert 'from lab.cma_population.policy import build' in Path('lab/fixed_existing/worker.py').read_text()

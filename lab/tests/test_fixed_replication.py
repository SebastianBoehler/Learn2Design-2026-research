"""Frozen panel, reusable native contract and two-lane finite resource graph."""
from datetime import timedelta
from pathlib import Path
import hashlib
import pytest
from lab.fixed_replication.protocol import assignment,lane_indices,enough_time,DEADLINE,RESERVATION_HOURS,paired
from lab.fixed_replication.plan import prepare
from lab.reset_age.transport import dependent_plan


def test_complete_pairs_and_hard_resource_sum():
    cases=[assignment(i) for i in range(4)]
    assert [c['method'] for c in cases]==['N','U','N','U']
    assert [c['topology_seed'] for c in cases]==[423,423,424,424]
    for i in (0,2):
        for k in ('topology_seed','optimizer_seed','proposal_seed','seconds'):assert cases[i][k]==cases[i+1][k]
    assert [lane_indices(i) for i in range(3)]==[(0,1),(2,),(3,)]
    assert RESERVATION_HOURS==(8+35/60)+2*(4+35/60)+3*5/60
    assert 24.93+RESERVATION_HOURS<44
    assert enough_time(2,DEADLINE-timedelta(hours=8,minutes=30))
    assert not enough_time(2,DEADLINE-timedelta(hours=8,minutes=29))
    for bad in (-1,4,True):
        with pytest.raises(ValueError):assignment(bad)


def test_scripts_bind_deadline_and_predecessor(tmp_path):
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/test')
    for i in range(3):
        local=tmp_path/str(i)
        s=prepare(local,remote,f'test-{i}','a'*64,'/usr/bin/python3',i)
        parent=dict(kind='afterok',job_id='2902214',cluster='galvani',user='gfh527',account='gehler',job_name='previous')
        s=dependent_plan(local,s,parent)
        b=(local/'job.sbatch').read_bytes()
        assert b'--dependency=afterok:2902214' in b
        assert b'--deadline=2026-09-22T06:00:00' in b
        assert s.script_sha256==hashlib.sha256(b).hexdigest()
        assert s.time_limit==('08:35:00' if i==0 else '04:35:00')


def test_pair_requires_same_native_pool():
    rows=[dict(assignment=assignment(i),method=assignment(i)['method'],loss=[.3,.28][i],
               identity=dict(base_hash='same'),initial_screen=dict(arrays=dict(candidates=dict(sha256='same')))) for i in (0,1)]
    assert paired(rows)['fixed_minus_native']==pytest.approx(-.02)
    rows[1]['initial_screen']['arrays']['candidates']['sha256']='other'
    with pytest.raises(ValueError):paired(rows)


def test_scientific_adapters_preserve_sealed_worker_and_validator():
    # Only the new case source/factory path differs from the proven runner.
    old=Path('lab/proposal_followup');new=Path('lab/fixed_replication')
    for name in ('worker.py','validate.py'):
        expected=(old/name).read_text().replace('lab/proposal_followup/prior.json','lab/fixed_replication/prior.json')
        expected=expected.replace('from .policy import build','from lab.cma_population.policy import build')
        expected=expected.replace('from .validation import pools','from lab.proposal_followup.validation import pools')
        assert (new/name).read_text()==expected

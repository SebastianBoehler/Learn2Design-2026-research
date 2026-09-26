"""Fixed schedule identity, resource admission and complete-control checks."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import pytest
from lab.flight_search.protocol import assignment, predecessor, compare
from lab.flight_search.plan import prepare, smoke_plan
from lab.flight_search.deploy import validate_plan
from lab.reset_age.transport import dependent_plan
from lab.proposal_followup.deploy import prior


def test_three_fixed_lanes_cover_each_reserved_comparator():
    rows=[assignment(i) for i in range(18)]
    for lane in range(3):
        ids=list(range(lane,18,3))
        assert [predecessor(i) for i in ids]==[None,*ids[:-1]]
        assert [rows[i]['topology_seed'] for i in ids]==[423,424,425,426,425,426]
    for seed in (425,426):
        assert sorted(r['method'] for r in rows if r['topology_seed']==seed)==['COUPLING','DE','JOINT','N','S','U']
    for invalid in (-1,18,True,'0'):
        with pytest.raises(ValueError):assignment(invalid)


def test_missing_comparator_cannot_produce_summary():
    with pytest.raises(ValueError):compare([])


def test_exact_pilot_and_science_resources_and_dependency(tmp_path):
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/flight-test')
    parent=dict(job_id='123456',cluster='galvani',user='gfh527',account='gehler',job_name='pilot-zero')
    for pilot in (False,True):
        target=tmp_path/str(pilot)
        spec=prepare(target,remote,'flight-test-'+str(pilot),'a'*64,'/usr/bin/python3',0,pilot)
        spec=dependent_plan(target,spec,prior(parent))
        validate_plan(target,spec,'a'*64,parent)
        assert spec.time_limit==('00:25:00' if pilot else '04:35:00')
        assert b'#SBATCH --kill-on-invalid-dep=yes' in (target/'job.sbatch').read_bytes()
        with pytest.raises(ValueError):validate_plan(target,replace(spec,gpus=2),'a'*64,parent)
        with pytest.raises(ValueError):validate_plan(target,spec,'a'*64,{**parent,'job_id':'654321'})
        (target/'job.sbatch').write_bytes((target/'job.sbatch').read_bytes()+b'#drift\n')
        with pytest.raises(ValueError):validate_plan(target,spec,'a'*64,parent)


def test_smoke_fits_same_single_gpu_lane(tmp_path):
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/flight-test')
    spec=smoke_plan(tmp_path/'smoke',task_id='flight-test-smoke',submission_nonce='flight-test-smoke',
        cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
        remote_campaign=remote/'smoke-0',remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256='a'*64)
    validate_plan(tmp_path/'smoke',spec,'a'*64,None)
    assert spec.gpus==1

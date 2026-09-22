"""Resealed evidence mutations exercise semantics beyond file/hash checking."""
import copy
import hashlib
import json

import numpy as np
import pytest

from lab.architecture_search import validate
from lab.architecture_search.initialization import initializer_source
from lab.architecture_search.protocol import assignment
from lab.public_reference.identity import ASSETS
from lab.public_reference.screen_audit import retain
from lab.reset_age.patch import fork_identity


def dump(path,value):
    path.write_text(json.dumps(value,allow_nan=False))


def seal(directory,row):
    row['files']={p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in directory.iterdir() if p.name not in ('result.json','validated.json')}
    dump(directory/'result.json',row)
    dump(directory/'validated.json',dict(source=row['source'],assignment=row['assignment'],
         result_sha256=hashlib.sha256((directory/'result.json').read_bytes()).hexdigest()))


def rewrite_array(directory,record,change):
    path=directory/record['file']
    with np.load(path,allow_pickle=False) as stored:
        data={key:stored[key].copy() for key in stored.files}
    change(data)
    path.unlink()
    return retain(path,data)


def batch(points,loss,requested,request_id,seconds,gradient):
    points=np.asarray(points,dtype=float);n=len(points)
    return dict(points=points,loss=np.asarray(loss,dtype=float),
                grad=points*2 if gradient else np.full_like(points,np.nan),
                feasible=np.isfinite(loss),penalty=np.zeros(n),seconds=np.full(n,seconds),
                gradient_call=np.full(n,gradient),requested=np.arange(n)<requested,
                request_id=np.full(n,request_id,dtype=np.int64))


@pytest.fixture
def evidence(tmp_path,monkeypatch):
    # Runtime qualification is independent of this local evidence-format test.
    monkeypatch.setattr(validate,'runtime_gate',lambda _:None)
    reference=ASSETS/'rank4_compatible.py';case=assignment(0)
    parent=fork_identity(reference,False)
    row=dict(source='synthetic-source',assignment=case,method='QN',status='success',
             runtime={},identity={'synthetic_fixture':True},entry_eval_count=0,
             scored_seconds=14400.1,loss=-.5,eval_count=1036,
             initialization_source=dict(parent_native=parent,initializer_sha256=
                hashlib.sha256(initializer_source(reference).encode()).hexdigest()))
    candidates=np.arange(3072,dtype=float).reshape(1024,3)/1000
    screen_loss=np.linspace(1.,3.,1024)
    row['initial_screen']=retain(tmp_path/'initial-screen.npz',dict(candidates=candidates,
        merits=screen_loss.copy(),losses=screen_loss,feasible=np.ones(1024,dtype=bool),
        fingerprints=np.zeros((1024,2))))
    row['selected_starts']=retain(tmp_path/'selected-starts.npz',dict(candidates=candidates[:16]))
    first=batch([[1,2,3],[2,3,4],[3,4,5],[3,4,5]],
                [2,1,np.inf,np.inf],3,1,200.,True)
    second=batch([[.1,.2,.3]]+[[.4,.5,.6]]*7,[-.5]+[-.2]*7,2,2,14399.,False)
    joined={key:np.concatenate([first[key],second[key]]) for key in first}
    record=retain(tmp_path/'evaluations-0000.npz',joined)
    row['search_evidence']=dict(evaluation_shards=[record],actual_evaluations=12,
        requested_evaluations=5,padding_evaluations=7,calls=2,retained={})
    curve=[dict(seconds=float(i+1),losses=screen_loss[i*8:(i+1)*8].tolist(),
                feasible=[True]*8) for i in range(128)]
    for data in (first,second):
        curve.append(dict(seconds=float(data['seconds'][0]),
            losses=[float(x) if np.isfinite(x) else None for x in data['loss']],
            feasible=data['feasible'].tolist()))
    dump(tmp_path/'curve.json',curve)
    dump(tmp_path/'scored-start.json',dict(source=row['source'],assignment=case,entry_eval_count=0))
    events=[dict(event='qn_start',chains=8,memory=8),dict(event='qn_iteration',
        accepted=[],failed=list(range(8)),curvature_admitted=[],alpha=[0]*8)]
    (tmp_path/'events.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in events))
    control=dict(identity=copy.deepcopy(row['identity']),algorithm_source=parent,
        initial_screen=copy.deepcopy(row['initial_screen']),selected_starts=copy.deepcopy(row['selected_starts']))
    seal(tmp_path,row)
    return tmp_path,row,{'423':control}


def check(evidence):
    directory,row,controls=evidence
    return validate.validated(directory,row['source'],0,controls)


def test_complete_resealed_evidence_accepts_real_padding_and_nonfinite_trials(evidence):
    assert check(evidence)['loss']==-.5


def test_generated_initializer_hash_cannot_be_substituted(evidence):
    directory,row,_=evidence
    row['initialization_source']['initializer_sha256']='0'*64
    seal(directory,row)
    with pytest.raises(ValueError,match='initializer source'):check(evidence)


@pytest.mark.parametrize('field,value',[('losses',99.),('feasible',False)])
def test_first_screen_curve_must_match_independent_array_identity(evidence,field,value):
    directory,row,_=evidence
    curve=json.loads((directory/'curve.json').read_text());curve[0][field][0]=value
    dump(directory/'curve.json',curve);seal(directory,row)
    with pytest.raises(AssertionError):check(evidence)


@pytest.mark.parametrize('mutation,message',[
    ('wrong_point',None),('nonprefix_mask','padding mask'),
    ('request_gap','request sequence'),('mode_mix','fixed batch identity'),
    ('value_gradient','claims gradients')])
def test_resealed_shard_semantics_reject_false_padding_or_calls(evidence,mutation,message):
    directory,row,_=evidence
    def change(data):
        if mutation=='wrong_point':data['points'][3,0]+=1
        elif mutation=='nonprefix_mask':data['requested'][:4]=[True,False,True,True]
        elif mutation=='request_gap':data['request_id'][4:]=3
        elif mutation=='mode_mix':data['gradient_call'][1]=False
        elif mutation=='value_gradient':data['grad'][4]=0.
    records=row['search_evidence']['evaluation_shards']
    records[0]=rewrite_array(directory,records[0],change);seal(directory,row)
    if message:
        with pytest.raises(ValueError,match=message):check(evidence)
    else:
        with pytest.raises(AssertionError):check(evidence)


def test_batch_count_cannot_be_relabelled_as_request_count(evidence):
    directory,row,_=evidence
    row['search_evidence']['calls']=3;seal(directory,row)
    with pytest.raises(ValueError,match='call accounting'):check(evidence)


def test_request_can_cross_shards_but_cannot_continue_after_padding():
    state={}
    first=batch(np.zeros((4,3)),np.ones(4),4,1,1.,True)
    assert validate.logged_calls(first,state)==(1,4)
    second=batch(np.ones((4,3)),np.ones(4),2,1,2.,True)
    assert validate.logged_calls(second,state)==(1,2)
    third=batch(np.ones((4,3)),np.ones(4),4,1,3.,True)
    with pytest.raises(ValueError,match='continued after padding'):
        validate.logged_calls(third,state)


def test_frozen_reference_bytes_are_required(evidence,tmp_path,monkeypatch):
    other=tmp_path/'different-reference';other.mkdir()
    (other/'rank4_compatible.py').write_text('class Fake: pass\n')
    monkeypatch.setattr(validate,'ASSETS',other)
    with pytest.raises(ValueError):check(evidence)

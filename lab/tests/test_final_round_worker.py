"""Real retained runtime and producer-to-validator contracts without scoring."""
import hashlib
import json
from pathlib import Path
import shutil
import time
from types import SimpleNamespace
import zipfile

import pytest

from lab.campaigns.durable_json import write_json_durable as save
from lab.experiment_scoring import endpoint, objective_trace
from lab.final_round_campaign import validation, worker
from lab.final_round_campaign.observed import ObservedObjective

ROOT = Path(__file__).resolve().parents[2]
RETAINED = ROOT / ('run_data/overnight-20260930/campaign-galvani-corrected/retained/'
                   '20261001T053955.470099Z')


def seal(root):
    names = ['plan.json','runtime-policy.json','assignments/q-SG.json','packages/SG.zip']
    names += [p.relative_to(root).as_posix() for p in (root/'repo').rglob('*.py')]
    files={name:validation.sha(root/name) for name in names}
    source=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    save(root/'source-manifest.json',dict(source_sha256=source,files=files))
    return source


@pytest.fixture
def retained(tmp_path):
    names=['lab/experiment_context.py','lab/experiment_scoring.py',
           'lab/round3_campaign/runtime.py','lab/campaigns/durable_json.py']
    names += [f'lab/final_round_campaign/{name}.py' for name in
              ('worker','validation','observed','driver')]
    for name in names:
        target=tmp_path/'repo'/name
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/name,target)
    # Deployment is not imported by standalone validation; include frozen closure.
    (tmp_path/'repo/lab/final_round_campaign/deployment.py').write_text('campaign = "test"\n')
    package=tmp_path/'packages/SG.zip'
    package.parent.mkdir()
    with zipfile.ZipFile(package,'w') as archive:
        archive.writestr('SCIENTIFIC_IDENTITY.json',json.dumps(dict(method='SG',algorithm_fork_sha256='exact')))
    row=dict(arm='q-SG',method='SG',case='qualification',qualification=True,
        package_sha256=validation.sha(package),budget_seconds=14400,stop_seconds=600,
        participant_runtime_cap_seconds=1440,validation_runtime_cap_seconds=60,
        base_hash='public-base',topology_seed=13,optimizer_seed=29)
    path=tmp_path/'assignments/q-SG.json'
    save(path,row)
    save(tmp_path/'plan.json',dict(assignments={'q-SG':row}))
    runtime=validation.read(RETAINED/'results/O1-N/runtime.json')
    policy=validation.read(RETAINED/'runtime-policy.json')
    policy['execution_environment']=runtime['execution_environment']
    save(tmp_path/'runtime-policy.json',policy)
    source=seal(tmp_path)
    output=tmp_path/'results/q-SG'
    output.mkdir(parents=True)
    save(output/'runtime.json',runtime)
    scoring=SimpleNamespace(endpoint=endpoint,objective_trace=objective_trace)
    public=SimpleNamespace(budget_exceeded=False,time_elapsed=601,max_time=14400,
        eval_count=0,time_steps=[],loss_history=[],is_feasible_history=[],start_logging=lambda:None)
    observed=ObservedObjective(public,row,source,output,save,scoring,validation.sha(output/'runtime.json'))
    observed.start_logging()
    public.time_steps=[1.,599.,601.]
    public.loss_history=[[-.3,-9.],[.2],[-.7]]
    public.is_feasible_history=[[True,False],[True],[True]]
    public.eval_count=4
    method=SimpleNamespace(get_execution_evidence=lambda:dict(method='SG',qualification=True,
        mechanism_executed=True,trial_evaluations=1))
    algorithm=SimpleNamespace(algorithm=method)
    result=dict(assignment=row,source_sha256=source,execution={'status':'returned'},
        identity=dict(base_hash='public-base',topology_seed=13,optimizer_seed=29),
        scientific_identity=dict(method='SG',algorithm_fork_sha256='exact'),
        execution_fork=dict(fork_sha256='exact'),
        runtime_sha256=validation.sha(output/'runtime.json'),returned_at_scored_seconds=601)
    return tmp_path,path,output,result,observed,algorithm


def retain(fixture):
    _,_,output,result,observed,algorithm=fixture
    return worker.retain(output,result,observed,algorithm,validation,save,time.monotonic()-700)


def refresh_hashes(output):
    save(output/'evidence.json',dict(files=validation.file_inventory(output)))


def test_real_retention_to_frozen_runtime_and_scoring_validation(retained):
    assert retain(retained) is None
    root,path,output,*_=retained
    receipt=validation.validate(root,path)
    assert receipt['endpoint']['score']==-.3
    assert receipt['endpoint']['excluded_late_samples']==1
    assert receipt['qualification'] is True
    assert receipt['cpu_count']==4
    assert receipt['memory_limit_bytes']==36077723648  # Actual page-rounded 105% of 32GiB.


def test_failed_execution_keeps_science_and_never_qualifies(retained):
    retained[3]['execution']=dict(status='failed',error='interrupted')
    assert retain(retained) is None
    root,path,output,*_=retained
    assert validation.read(output/'result.json')['endpoint']['score']==-.3
    with pytest.raises(ValueError,match='did not complete'):
        validation.validate(root,path)


def test_nonfinite_optional_evidence_does_not_erase_science(retained):
    retained[5].algorithm.get_execution_evidence=lambda:dict(gain=float('nan'))
    assert isinstance(retain(retained),ValueError)
    root,path,output,*_=retained
    result=validation.read(output/'result.json')
    assert result['endpoint']['score']==-.3
    assert 'method_evidence_error' in result
    assert validation.read(output/'trace.json')['trace']
    with pytest.raises(ValueError,match='did not complete'):
        validation.validate(root,path)


def test_skip_only_mechanics_cannot_qualify(retained):
    retained[5].algorithm.get_execution_evidence=lambda:dict(method='SG',qualification=True,
                                                            mechanism_executed=False)
    retain(retained)
    with pytest.raises(ValueError,match='exercise declared mechanism'):
        validation.validate(retained[0],retained[1])


def test_returned_early_cannot_masquerade_as_full_registered_stage(retained):
    retained[3]['returned_at_scored_seconds']=599
    retain(retained)
    with pytest.raises(ValueError,match='complete scored horizon'):
        validation.validate(retained[0],retained[1])


def test_changed_raw_file_or_method_state_detected(retained):
    retain(retained)
    root,path,output,*_=retained
    state=output/'method-state'
    state.mkdir()
    (state/'state.json').write_text('{}')
    with pytest.raises(ValueError,match='inventory or hashes'):
        validation.validate(root,path)


def test_runtime_environment_checked_without_requiring_same_gpu_uuid(retained):
    retain(retained)
    root,path,output,*_=retained
    runtime=validation.read(output/'runtime.json')
    policy=validation.read(root/'runtime-policy.json')
    different=dict(runtime,execution_environment=dict(runtime['execution_environment'],OMP_NUM_THREADS='1'))
    with pytest.raises(ValueError,match='execution environment'):
        validation.check_environment(root,different)
    validation.check_environment(root,dict(runtime,gpu_uuid='another-allocation'))


def test_qualification_configuration_is_never_used_in_science(tmp_path):
    calls=[]
    method=SimpleNamespace(set_qualification_mode=lambda:calls.append('qualification'),
        set_evidence_directory=lambda path:calls.append(path))
    algorithm=SimpleNamespace(algorithm=method)
    worker.configure_method(algorithm,dict(qualification=False),tmp_path)
    assert calls==[tmp_path/'method-state']
    worker.configure_method(algorithm,dict(qualification=True),tmp_path)
    assert calls[-2:]==['qualification',tmp_path/'method-state']


def test_prelogging_evaluations_and_repeat_start_rejected(retained):
    observed=retained[4]
    with pytest.raises(ValueError,match='repeated'):
        observed.start_logging()
    observed._started=False
    observed._objective.eval_count=1
    with pytest.raises(ValueError,match='preceded logging'):
        observed.start_logging()


def test_exact_executed_fork_is_bound_to_scientific_identity():
    algorithm=SimpleNamespace(algorithm=SimpleNamespace(module=SimpleNamespace(
        source_fork=dict(fork_sha256='exact'))))
    assert worker.verify_fork(algorithm,dict(algorithm_fork_sha256='exact'))['fork_sha256']=='exact'
    with pytest.raises(ValueError,match='fork differs'):
        worker.verify_fork(algorithm,dict(algorithm_fork_sha256='different'))


def test_late_package_import_cannot_escape_frozen_extraction(tmp_path,monkeypatch):
    import sys
    monkeypatch.setitem(sys.modules,'lab.late_escape',SimpleNamespace(__file__='/outside/late.py'))
    with pytest.raises(ValueError,match='dependency escaped'):
        worker.verify_dependencies(tmp_path)


def test_actual_complete_n_raw_is_accepted_by_new_method_neutral_seam(retained):
    root,path,output,result,observed,algorithm=retained
    actual=validation.read(RETAINED/'results/O1-N/result.json')
    trace=validation.read(RETAINED/'results/O1-N/trace.json')['trace']
    row=dict(result['assignment'],method='N',arm='q-SG',qualification=False,
             stop_seconds=14400,participant_runtime_cap_seconds=16200,validation_runtime_cap_seconds=600)
    row.update({key:actual['identity'][key] for key in ('base_hash','topology_seed','optimizer_seed')})
    shutil.copyfile(RETAINED/'packages/N.zip',root/'packages/N.zip')
    row['package_sha256']=validation.sha(root/'packages/N.zip')
    save(path,row)
    save(root/'plan.json',dict(assignments={'q-SG':row}))
    manifest=validation.read(root/'source-manifest.json')
    names=list(manifest['files'])+['packages/N.zip']
    files={name:validation.sha(root/name) for name in names}
    source=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    save(root/'source-manifest.json',dict(source_sha256=source,files=files))
    with zipfile.ZipFile(root/'packages/N.zip') as package:
        identity=json.loads(package.read('SCIENTIFIC_IDENTITY.json'))
    public=observed._objective
    public.time_steps=[r['seconds'] for r in trace]
    public.loss_history=[r['losses'] for r in trace]
    public.is_feasible_history=[r['feasible'] for r in trace]
    public.eval_count=actual['eval_count']
    public.time_elapsed=actual['scored_seconds']
    observed._assignment=row
    result.update(assignment=row,source_sha256=source,identity=actual['identity'],
        returned_at_scored_seconds=actual['returned_at_scored_seconds'],scientific_identity=identity,
        execution_fork=actual['policy']['algorithm_fork'])
    algorithm.algorithm=SimpleNamespace()
    marker=validation.read(output/'scored-start.json')
    marker.update(assignment=row,source_sha256=source,package_sha256=row['package_sha256'])
    save(output/'scored-start.json',marker)
    assert retain(retained) is None
    receipt=validation.validate(root,path)
    assert receipt['endpoint']==actual['endpoint']
    assert receipt['method']=='N' and receipt['qualification'] is False

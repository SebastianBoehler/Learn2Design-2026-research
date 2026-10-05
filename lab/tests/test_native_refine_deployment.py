"""Budget, source binding and detached independent-lane admission barriers."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest

from lab.native_refine_overnight import deployment as d, dispatch


def write(path, row):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(row))


@pytest.fixture
def prepared(tmp_path):
    root = tmp_path/'prepared'
    root.mkdir()
    plan = dict(campaign=d.CAMPAIGN, target=dict(d.IDENTITY, ssh_alias='mlcloud-galvani',
        remote_root=str(d.REMOTE), runtime_executable=d.PYTHON),
        resources=dict(max_concurrent_gpus=2, max_allocated_gpu_seconds=104400),
        schedule=dict(science_latest_start='2026-09-30T19:30:00+02:00'),
        analysis=dict(partition='cpu-galvani', qos='normal', cpus=2, memory='8G', time_limit='16:30:00'))
    write(root/'plan.json', plan)
    write(root/'runtime-policy.json', {'packages': {}})
    names = [f'repo/lab/native_refine_overnight/{name}.py'
             for name in ('driver','worker','validation','deployment','dispatch','analysis')]
    names += ['repo/lab/campaigns/durable_artifacts.py', 'repo/lab/round3_campaign/runtime.py']
    names += [f'packages/{method}.zip' for method in d.METHODS]
    names += [f'assignments/{stage}-{method}.json'
              for stage in ('mechanics','O1','O2','O3') for method in d.METHODS]
    for name in names:
        path = root/name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('frozen test bytes: '+name)
    files = {str(path.relative_to(root)): d.digest(path) for path in root.rglob('*') if path.is_file()}
    source = hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    write(root/'source-manifest.json', dict(source_sha256=source,files=files))
    write(root/'authorization.json', dict(campaign=d.CAMPAIGN,source_sha256=source,authorized=True,
        methods=list(d.METHODS),max_concurrent_gpus=2,max_allocated_gpu_seconds=104400))
    row = d.prepare_controls(root,source,plan)
    return root,row


def specs(prepared):
    return d.controls(prepared[0])[2]


def closed(root, spec, result):
    directory = dispatch.local(root,spec.campaign_dir)
    result_path = dispatch.local(root,spec.result_path)
    write(result_path,result)
    job = '2929001' if result.get('method') == 'N' else '2929002'
    identity = spec.identity(job)
    write(directory/'identity.json',identity)
    sha = d.digest(result_path)
    write(directory/'terminal.json',dict(identity,schema='learn2design.slurm-terminal.v1',
        state='COMPLETED',exit_code='0:0',elapsed='00:10:00',result_sha256=sha))
    write(directory/'outcome.json',dict(schema='learn2design.slurm-controller-outcome.v1',status='success',
        **{k:identity[k] for k in ('task_id','experiment','submission_nonce','cluster','user',
                                  'source_sha256','script_sha256')},
        job_id=job,state='COMPLETED',exit_code='0:0',elapsed='00:10:00',result_sha256=sha))


def mechanics(prepared):
    root,_ = prepared
    all_specs = specs(prepared)
    for method in d.METHODS:
        spec = all_specs['mechanics-'+method]
        driver = dispatch.local(root,spec.result_path).parent
        write(driver/'validation.json',dict(status='validated',method=method))
        closed(root,spec,dict(status='validated',source_sha256=spec.source_sha256,
            method=method,stage='mechanics',job_id='2929001' if method=='N' else '2929002',
            files={'validation.json':d.digest(driver/'validation.json')}))


def submitter(calls):
    def submit(directory,task):
        calls.append(task)
        return SimpleNamespace(task_id=task.task_id,status='starting',pid=42)
    return submit


def test_render_exact_independent_resources_and_budget(prepared):
    root,row=prepared
    assert row['allocated_gpu_seconds']==104040 < 104400
    for kind,spec in specs(prepared).items():
        batch=root/d.location(kind)/'control/job.sbatch'
        subprocess.run(['/bin/bash','-n',str(batch)],check=True)
        text=batch.read_text()
        assert '#SBATCH --no-requeue' in text
        assert '#SBATCH --dependency' not in text
        if kind=='analysis':
            assert spec.gpus==0 and spec.cpus==2 and spec.memory=='8G'
            assert spec.partition=='cpu-galvani' and spec.time_limit=='16:30:00'
            assert '#SBATCH --gpus' not in text and 'CUDA_VISIBLE_DEVICES=\n' in text
        else:
            assert spec.gpus==1 and spec.cpus==4 and spec.memory=='32G'
            assert spec.time_limit=={'infra':'00:04:00','mechanics':'00:25:00',
                                     'science':'14:00:00'}[kind.split('-')[0]]
            assert 'JAX_ENABLE_X64=true' in text


def test_controls_are_no_clobber_and_reject_tampering(prepared):
    root,row=prepared
    with pytest.raises(FileExistsError):
        d.prepare_controls(root,row['source_sha256'],d.read(root/'plan.json'))
    path=root/'lanes/science-N/control/job.sbatch'
    path.write_text(path.read_text()+'echo changed\n')
    with pytest.raises(ValueError,match='control differs'):
        d.controls(root)


def test_changed_source_blocks_every_controller(prepared):
    root,_=prepared
    (root/'packages/N.zip').write_text('changed')
    with pytest.raises(ValueError,match='frozen source differs'):
        dispatch.execute(root,submit=lambda *a:pytest.fail('must not submit'))


def test_missing_mechanics_blocks_science_durably(prepared,monkeypatch):
    root,_=prepared
    monkeypatch.setattr(dispatch,'qualify_infrastructure',lambda *a:dict(status='validated'))
    with pytest.raises(FileNotFoundError):
        dispatch.execute(root,submit=lambda *a:pytest.fail('must not submit'))
    assert d.read(root/'dispatch/science/failed.json')['status']=='failed'


def test_mechanics_requires_terminal_and_unchanged_evidence(prepared):
    mechanics(prepared)
    root,_=prepared
    assert dispatch.qualify_mechanics(root,specs(prepared))['status']=='validated'
    path=root/'lanes/mechanics-N/driver/validation.json'
    path.write_text('{}')
    with pytest.raises(ValueError,match='mechanics evidence differs'):
        dispatch.qualify_mechanics(root,specs(prepared))


def test_science_independent_one_shot_and_no_ssh_command(prepared,monkeypatch):
    root,_=prepared
    mechanics(prepared)
    monkeypatch.setattr(dispatch,'qualify_infrastructure',lambda *a:dict(status='validated'))
    calls=[]
    dispatch.execute(root,submit=submitter(calls),wall=lambda:0)
    assert len(calls)==2 and len({task.task_id for task in calls})==2
    assert all(task.command[3]=='run' and 'ssh' not in task.command for task in calls)
    assert all(task.cwd.endswith(('science-N','science-NR')) for task in calls)
    with pytest.raises(FileExistsError):
        dispatch.execute(root,submit=lambda *a:pytest.fail('duplicate submit'),wall=lambda:0)


def test_one_controller_start_failure_does_not_block_other_lane(prepared,monkeypatch):
    root,_=prepared
    mechanics(prepared)
    monkeypatch.setattr(dispatch,'qualify_infrastructure',lambda *a:dict(status='validated'))
    calls=[]
    def submit(directory,task):
        calls.append(task)
        if task.task_id.endswith('science-n'):
            raise RuntimeError('first local supervisor failed')
        return SimpleNamespace(task_id=task.task_id,status='starting',pid=42)
    with pytest.raises(RuntimeError,match='one-shot dispatch failures'):
        dispatch.execute(root,submit=submit,wall=lambda:0)
    assert len(calls)==2
    assert (root/'dispatch/science/science-NR-dispatched.json').exists()


def test_cpu_analysis_is_independent_of_missing_gpu_gates(prepared):
    root,_=prepared
    calls=[]
    dispatch.execute(root,phase='analysis',submit=submitter(calls),wall=lambda:10**12)
    assert len(calls)==1 and calls[0].task_id.endswith('-analysis')


def test_late_admission_submits_no_science(prepared,monkeypatch):
    root,_=prepared
    mechanics(prepared)
    monkeypatch.setattr(dispatch,'qualify_infrastructure',lambda *a:dict(status='validated'))
    with pytest.raises(RuntimeError,match='cutoff'):
        dispatch.execute(root,submit=lambda *a:pytest.fail('late submit'),wall=lambda:10**12)


def test_standalone_verifier_imports_no_lab_before_source_check(prepared):
    root,_=prepared
    path=Path(d.__file__).resolve()
    code=('import importlib.util,sys; '
          f's=importlib.util.spec_from_file_location("frozen_deployment",{str(path)!r}); '
          'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); '
          f'm.verify_source(m.Path({str(root)!r})); '
          'assert not any(k=="lab" or k.startswith("lab.") for k in sys.modules)')
    subprocess.run([str(Path('.venv/bin/python').resolve()),'-I','-c',code],check=True)


def test_autonomous_preflight_and_analysis_dispatch_survive_without_ssh(prepared,monkeypatch):
    root,_=prepared
    all_specs=specs(prepared)
    monkeypatch.setattr(dispatch,'qualify_infrastructure',lambda *a:dict(status='validated'))
    calls=[]
    def submit(directory,task):
        kind=next(k for k,spec in all_specs.items() if spec.task_id==task.task_id)
        calls.append(kind)
        if kind=='infra':
            closed(root,all_specs[kind],dict(status='success'))
        if kind=='mechanics-NR':
            mechanics(prepared)
        return SimpleNamespace(task_id=task.task_id,status='starting',pid=42)
    dispatch.execute(root,phase='autonomous',submit=submit,wall=lambda:0,
                     sleep=lambda _:pytest.fail('completed preflight must not wait'))
    assert calls==['analysis','infra','mechanics-N','mechanics-NR','science-N','science-NR']
    assert (root/'dispatch/autonomous/complete.json').exists()


def test_infrastructure_probe_uses_only_allocated_scoped_gpu(prepared):
    root,_=prepared
    text=(root/'infra-smoke/control/job.sbatch').read_text()
    assert 'exec srun --exclusive --exact' in text
    assert "--id=" in d.PROBE and "runtime['gpu_pci']" in d.PROBE
    assert 'lab.campaigns.mlcloud_smoke_payload' not in text
    compile(d.PROBE,'allocated-runtime-probe','exec')

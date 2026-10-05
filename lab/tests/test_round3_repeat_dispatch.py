"""The delayed gate must never release science on failed or changed qualification."""
from dataclasses import replace
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from lab.round3_repeat import dispatch
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.round3_repeat.driver import ARMS, CAMPAIGN

ROOT = Path(__file__).resolve().parents[2]


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


@pytest.fixture
def prepared(tmp_path, monkeypatch):
    source=ROOT/'run_data/round3-repeat-20260930/prepared-armed'
    deployment=dispatch.read(source/'repeat-deployment.json')
    root=tmp_path/'prepared'; root.mkdir()
    predecessor=tmp_path/'previous'
    write(predecessor/'infra-smoke/outcome.json',{})
    write(root/'repeat-plan.json',dict(campaign=CAMPAIGN,latest_start='2026-09-30T14:00:00+02:00'))
    write(root/'repeat-authorization.json',dict(authorized=True,source_sha256='a'*64,
        arms=list(ARMS),max_concurrent_gpus=4,max_allocated_gpu_seconds=67440))
    for arm in ARMS:
        spec=SlurmJobSpec.from_dict(deployment['tasks'][arm])
        lane=root/'lanes'/arm
        spec=replace(spec,campaign_dir=lane,stdout_path=lane/'logs/%j.out',
            stderr_path=lane/'logs/%j.err',result_path=lane/'driver/complete.json',source_sha256='a'*64)
        script=(source/f'lanes/{arm}/control/job.sbatch').read_bytes()
        write(lane/'control/spec.json',spec.as_dict())
        (lane/'control/job.sbatch').write_bytes(script)
        deployment['tasks'][arm]=spec.as_dict()
    write(root/'repeat-deployment.json',deployment)
    monkeypatch.setattr(dispatch,'verify_source',lambda _:dict(source_sha256='a'*64))
    monkeypatch.setattr(dispatch,'qualify',lambda *a:dict(status='validated'))
    return root,predecessor


def run(prepared, submit, at='2026-09-30T09:40:00+02:00'):
    root,predecessor=prepared
    dispatch.execute(root,predecessor=predecessor,submit=submit,
        wall=lambda:dispatch.epoch(at),sleep=lambda _:pytest.fail('gate already exists'))


def test_four_independent_one_shot_controllers(prepared):
    calls=[]
    run(prepared,lambda directory,task:(calls.append(task) or SimpleNamespace(status='starting',pid=42)))
    assert len(calls)==4 and len({task.task_id for task in calls})==4
    assert all(task.command[3]=='run' for task in calls)
    assert (prepared[0]/'dispatch/complete.json').exists()
    with pytest.raises(FileExistsError):
        run(prepared,lambda *a:pytest.fail('duplicate submit'))


def test_failed_qualification_releases_no_science(prepared,monkeypatch):
    def failed(*args):
        raise ValueError('failed runtime')
    monkeypatch.setattr(dispatch,'qualify',failed)
    with pytest.raises(ValueError,match='failed runtime'):
        run(prepared,lambda *a:pytest.fail('must not submit'))
    assert (prepared[0]/'dispatch/failed.json').exists()


def test_late_dispatch_releases_no_science(prepared):
    with pytest.raises(TimeoutError):
        run(prepared,lambda *a:pytest.fail('must not submit'),'2026-09-30T14:00:00+02:00')


def test_changed_executed_worker_cannot_reuse_infrastructure(monkeypatch,tmp_path):
    names=('runtime-policy.json','repo/lab/round3_campaign/worker.py',
        'repo/lab/round3_campaign/validation.py','repo/lab/round3_campaign/runtime.py',
        'repo/lab/round3_campaign/deployment.py','repo/lab/experiment_context.py',
        'repo/lab/experiment_scoring.py','packages/N.zip','packages/R.zip')
    original=dict(source_sha256=dispatch.PREDECESSOR_SOURCE,files=dict.fromkeys(names,'same'))
    changed=dict(source_sha256='new',files=dict(original['files']))
    changed['files']['repo/lab/round3_campaign/worker.py']='different'
    monkeypatch.setattr(dispatch,'verify_source',lambda path:original if path==dispatch.PREDECESSOR else changed)
    with pytest.raises(ValueError,match='boundary changed'):
        dispatch.qualify(tmp_path)

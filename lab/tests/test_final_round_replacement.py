"""Admission and independent per-stage failure gates for the replacement."""
from datetime import datetime
import json
from pathlib import Path
import pytest
from lab.final_round_replacement import deployment,driver


def test_frozen_replacement_preserves_panel_horizons_and_joint_cap():
    root=Path('run_data/final-four-sgr-20261001/frozen')
    if not root.exists():pytest.skip('local frozen research receipt unavailable')
    m,p,s=deployment.controls(root)
    assert p['resources']['total_max_gpu_seconds']<275040<288000
    assert sum(v['stop_seconds'] for v in p['assignments'].values() if not v['qualification'])==3*14400
    batch=deployment.render_batch(s['SG']).decode()
    assert '--deadline=2026-10-02T09:00:00' in batch and '--no-requeue' in batch
    assert s['SG'].gpus==1 and s['SG'].time_limit=='14:29:00'


def fixture(monkeypatch,tmp_path):
    frozen=Path('run_data/final-four-sgr-20261001/frozen')
    if not frozen.exists():pytest.skip('local frozen research receipt unavailable')
    m,p,s=deployment.controls(frozen)
    job='12345';identity=s['SG'].identity(job)
    path=tmp_path/'lanes/SG';path.mkdir(parents=True);(path/'identity.json').write_text(json.dumps(identity))
    env=dict(SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',SLURM_JOB_PARTITION='a100-galvani',
        SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='4',SLURM_MEM_PER_NODE='32768',SLURM_JOB_ID=job,SLURM_JOB_GPUS='1')
    monkeypatch.setattr(driver,'controls',lambda root:(m,p,s))
    clock=datetime.fromisoformat('2026-10-01T14:00:00+00:00').timestamp()
    def runner(*args):
        (tmp_path/'infra/qualification.json').write_text(json.dumps(dict(status='validated',source_sha256=m['source_sha256'],job_id=job,runtime_compatibility_sha256='a'*64)))
    return m,p,s,env,clock,runner


def test_late_admission_never_starts_gpu_step(monkeypatch,tmp_path):
    m,p,s,env,clock,runner=fixture(monkeypatch,tmp_path)
    def forbidden(*args):pytest.fail('late allocation dispatched')
    with pytest.raises(TimeoutError,match='admission'):
        driver.execute(tmp_path,runner=forbidden,wall=lambda:clock+20000,mono=lambda:0,env=env,user='gfh527')
    assert (tmp_path/'lanes/SG/driver/not-run.json').is_file()


def test_failed_qualification_never_advances(monkeypatch,tmp_path):
    m,p,s,env,clock,runner=fixture(monkeypatch,tmp_path);calls=[]
    def failed(root,state,row,*args):
        calls.append(row['arm']);raise ValueError('qualification failure')
    monkeypatch.setattr(driver,'run_stage',failed)
    with pytest.raises(ValueError,match='qualification failure'):
        driver.execute(tmp_path,runner=runner,wall=lambda:clock,mono=lambda:0,env=env,user='gfh527')
    assert calls==['qualification-SGR']
    assert (tmp_path/'lanes/SG/driver/failed.json').is_file()


def test_own_validators_advance_all_three_complete_cases(monkeypatch,tmp_path):
    m,p,s,env,clock,runner=fixture(monkeypatch,tmp_path);calls=[]
    def stage(root,state,row,*args):
        calls.append(row['arm']);(root/'results'/row['arm']).mkdir(parents=True)
        return dict(status='validated',source_sha256=m['source_sha256'],job_id=env['SLURM_JOB_ID'],
            arm=row['arm'],method='SG',zip_sha256=row['package_sha256'],qualification=row['qualification'],
            runtime_compatibility_sha256='a'*64),1
    monkeypatch.setattr(driver,'run_stage',stage)
    driver.execute(tmp_path,runner=runner,wall=lambda:clock,mono=lambda:0,env=env,user='gfh527')
    assert calls==['qualification-SGR','J2-SGR','J3-SGR','J4-SGR']
    assert (tmp_path/'lanes/SG/driver/complete.json').is_file()

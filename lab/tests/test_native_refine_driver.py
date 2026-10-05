"""Independent complete-horizon progression and own-lane failure boundaries."""
from pathlib import Path
from types import SimpleNamespace
import json

import pytest

from lab.native_refine_overnight import driver

SOURCE = 'a' * 64


def fixture(tmp_path, monkeypatch):
    root = tmp_path
    rows = {f'O{i}-N': dict(arm=f'O{i}-N', method='N', package_sha256='b'*64)
            for i in (1, 2, 3)}
    plan = dict(target=dict(cluster='galvani', account='gehler', partition='a100-galvani', user='gfh527'),
        schedule=dict(cluster_validation_finish_by='2026-10-01T09:30:00+02:00',
                      science_latest_start='2026-09-30T19:30:00+02:00',
                      lane_sequence=['O1', 'O2', 'O3']), assignments=rows)
    identity = dict(source_sha256=SOURCE, job_id='417')
    lane = root / 'lanes/science-N';lane.mkdir(parents=True)
    (lane / 'identity.json').write_text(json.dumps(identity))
    # A failed sibling is deliberately present but never becomes a dependency.
    sibling = root / 'lanes/science-NR/driver';sibling.mkdir(parents=True)
    (sibling / 'failed.json').write_text('{"status":"failed"}')
    for name, row in rows.items():
        path = root / f'assignments/{name}.json';path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(row))
    manifest = dict(source_sha256=SOURCE, files={'packages/N.zip':'b'*64})
    spec = SimpleNamespace(identity=lambda job: identity)
    monkeypatch.setattr(driver, 'controls', lambda root: (manifest, plan, {'science-N':spec}))
    monkeypatch.setattr(driver, 'verify_source', lambda root: manifest)
    env = dict(SLURM_CLUSTER_NAME='galvani',SLURM_JOB_ACCOUNT='gehler',
        SLURM_JOB_PARTITION='a100-galvani',SLURM_NTASKS='1',SLURM_CPUS_PER_TASK='4',
        SLURM_MEM_PER_NODE='32768',SLURM_JOB_ID='417',SLURM_JOB_GPUS='0')
    wall = driver.epoch('2026-09-30T18:00:00+02:00')
    return root, env, wall, rows


def runner_for(root, seen, fail=None):
    def run(commands, deadline, absolute, cleanup=None):
        argv, out, err = commands[0]
        row = json.loads(Path(argv[argv.index('--assignment')+1]).read_text())
        seen.append((row['arm'], 'validation' if 'validation.py' in ' '.join(argv) else 'worker'))
        if row['arm'] == fail:
            raise RuntimeError('own worker failed')
        output = root / f"results/{row['arm']}";output.mkdir(parents=True, exist_ok=True)
        receipt = dict(status='validated',source_sha256=SOURCE,job_id='417',
            arm=row['arm'],method='N',zip_sha256='b'*64,runtime_compatibility_sha256='c'*64)
        out.write_text(json.dumps(receipt));err.write_text('')
    return run


def test_failed_sibling_does_not_block_own_three_cases(tmp_path, monkeypatch):
    root, env, wall, rows = fixture(tmp_path, monkeypatch)
    seen = []
    driver.execute(root,'N','science',runner=runner_for(root,seen),
                   wall=lambda:wall,mono=lambda:0,env=env,user='gfh527')
    assert seen == [(name,phase) for name in rows for phase in ('worker','validation')]
    complete = json.loads((root/'lanes/science-N/driver/complete.json').read_text())
    assert complete['status'] == 'validated'
    assert len(complete['arms']) == 3
    assert (root/'results/O3-N/validation.json').exists()


def test_own_failure_retains_prior_case_and_stops_own_successors(tmp_path, monkeypatch):
    root, env, wall, _ = fixture(tmp_path, monkeypatch)
    seen = []
    with pytest.raises(RuntimeError,match='own worker failed'):
        driver.execute(root,'N','science',runner=runner_for(root,seen,fail='O2-N'),
                       wall=lambda:wall,mono=lambda:0,env=env,user='gfh527')
    assert (root/'results/O1-N/validation.json').exists()
    assert not (root/'results/O3-N').exists()
    assert (root/'lanes/science-N/driver/failed.json').exists()
    assert (root/'lanes/science-NR/driver/failed.json').exists()


def test_late_start_is_unrun_without_shortening(tmp_path, monkeypatch):
    root, env, wall, _ = fixture(tmp_path, monkeypatch)
    seen = []
    with pytest.raises(TimeoutError,match='after frozen cutoff'):
        driver.execute(root,'N','science',runner=runner_for(root,seen),
                       wall=lambda:wall+2*3600,mono=lambda:0,env=env,user='gfh527')
    assert seen == []
    assert (root/'lanes/science-N/driver/not-run.json').exists()

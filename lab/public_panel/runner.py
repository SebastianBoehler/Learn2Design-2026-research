"""Two durable GPU-free lane coordinators; each probe and prefix exits separately."""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import traceback
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from .identity import require_source
from .protocol import PACKAGES, assignment, admission, DEADLINE


def require_environment():
    expected = dict(JAX_ENABLE_X64='1',PYTHONHASHSEED='0',
        JAX_ENABLE_COMPILATION_CACHE='false',PYTHONDONTWRITEBYTECODE='1')
    if any(os.environ.get(k) != v for k,v in expected.items()):
        raise ValueError('public panel precision/cache environment differs')


def no_failure(root):
    if any((root/'failures'/f'{lane}.json').exists() for lane in ('a','b')):
        raise RuntimeError('public panel lane failed; stop admitting subsequent blocks')


def wait_for(path, root, seconds):
    end = time.monotonic()+seconds
    while time.monotonic() < end:
        no_failure(root)
        if path.is_file():
            return json.loads(path.read_text())
        time.sleep(1)
    raise TimeoutError('public panel readiness expired: '+str(path))


def require_job(root, lane, source):
    jobs = wait_for(root/'jobs.json',root,300)
    if (jobs['source'] != source or set(jobs['jobs']) != {'a','b'}
            or len(set(jobs['jobs'].values())) != 2
            or jobs['jobs'][lane] != os.environ.get('SLURM_JOB_ID')):
        raise ValueError('public panel allocation identity mismatch')


def setup(root, lane, source):
    python = root/'venv/bin/python'
    ready = dict(source=source, packages=list(PACKAGES), python=str(python))
    if lane == 'a':
        if (root/'venv').exists():
            raise FileExistsError('public panel runtime already exists')
        frozen(root/'runtime-setup.json',ready)
        subprocess.run([sys.executable,'-m','venv',str(root/'venv')],check=True,timeout=60)
        subprocess.run([str(python),'-m','pip','install','--disable-pip-version-check',
            '--no-input','--only-binary=:all:',*PACKAGES],check=True,timeout=600)
        frozen(root/'runtime-ready.json',ready)
    elif wait_for(root/'runtime-ready.json',root,900) != ready:
        raise ValueError('public panel shared runtime differs')
    return python


def run(root, lane, source):
    require_environment()
    require_source(source)
    require_job(root,lane,source)
    admission(0)
    if Path(sys.prefix).resolve() != (root/'venv').resolve():
        python = setup(root,lane,source)
        subprocess.run([str(python),'-m',__spec__.name,'--root',str(root),
            '--lane',lane,'--source',source],check=True,timeout=26500)
        return
    frozen(root/lane/'science/coordinator-process-gate.json',require_gpu_free_processes((os.getpid(),)))
    rows = []
    for index in range(6):
        no_failure(root)
        admission(index)
        require_source(source)
        command = [sys.executable,'-m','lab.public_panel.worker','--root',str(root),
            '--lane',lane,'--index',str(index),'--source',source]
        subprocess.run(command+['--probe-only'],check=True,timeout=300)
        directory = root/'blocks'/str(index)/lane
        probe = json.loads((directory/'probe.json').read_text())
        frozen(directory/'probe-exit-gate.json',require_gpu_free_processes((os.getpid(),probe['probe_pid'])))
        subprocess.run(command,check=True,timeout=4000)
        result = json.loads((directory/'result.json').read_text())
        if result['status'] != 'success' or result['source'] != source:
            raise ValueError('public panel worker failed')
        rows.append(dict(assignment=assignment(lane,index),validation=result['validation']))
        save(root/lane/'science/progress.json',dict(source=source,completed_blocks=len(rows),rows=rows))
    frozen(root/lane/'science/summary.json',dict(status='success',source=source,lane=lane,
        rows=rows, ended_at=datetime.now(timezone.utc).isoformat(),promotion_authorized=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--lane',choices=('a','b'),required=True)
    parser.add_argument('--source',required=True)
    args = parser.parse_args()
    try:
        run(**vars(args))
    except BaseException:
        row = dict(status='failed',source=args.source,lane=args.lane,error=traceback.format_exc())
        for path in (args.root/'failures'/f'{args.lane}.json',args.root/args.lane/'science/summary.json'):
            if not path.exists():
                frozen(path,row)
        raise


if __name__ == '__main__':
    main()

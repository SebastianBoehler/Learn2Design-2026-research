"""Allocated zero-Objective CUDA/dependency gate before a wave starts."""
import importlib.metadata
import os
import platform
import socket
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.round3_campaign.runtime import capture,check
from lab.final_round_campaign.validation import check_environment
from lab.gradient_de_campaign.contract import CAMPAIGN,PYTHON,location,read,save,digest
from lab.gradient_de_campaign.controls import controls


def execute(root,wave):
    root=Path(root).resolve(strict=True)
    manifest,plan,specs=controls(root)
    kind=wave+'-infra'
    directory=root/location(kind)
    policy=read(root/'runtime-policy.json')
    save(directory/'visibility-before-import.json',dict(objective_evaluations=0,
        environment={k:os.environ.get(k) for k in ('CUDA_VISIBLE_DEVICES','SLURM_JOB_GPUS',
            'SLURM_STEP_GPUS','SLURM_GPU_BIND','SLURM_TRES_BIND')},
        hostname=socket.gethostname(),cpu_affinity=sorted(os.sched_getaffinity(0)),
        cgroup=Path('/proc/self/cgroup').read_text()))
    if socket.gethostname().split('.')[0]=='galvani-cn213':
        raise ValueError('scheduler admitted excluded failure node')
    packages={k:importlib.metadata.version(k) for k in policy['packages']}
    if packages!=policy['packages'] or sys.executable!=PYTHON:
        raise ValueError('frozen executable/dependencies differ')
    runtime=capture(policy)
    save(directory/'runtime.json',runtime)
    check(runtime,policy)
    check_environment(root,runtime)
    if read(directory/'identity.json')!=specs[kind].identity(runtime['job_id']):
        raise ValueError('own infrastructure allocation differs')
    save(directory/'runtime-metadata.json',dict(source_sha256=manifest['source_sha256'],
        packages=packages,executable=sys.executable,python=platform.python_version(),
        runtime_policy_sha256=digest(root/'runtime-policy.json'),objective_evaluations=0))
    save(directory/'result.json',dict(status='success',experiment=CAMPAIGN,
        task_id=specs[kind].task_id,job_id=runtime['job_id'],source_sha256=manifest['source_sha256'],
        runtime_sha256=digest(directory/'runtime.json'),objective_evaluations=0))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--wave',default='W1')
    args=parser.parse_args()
    execute(args.root,args.wave)

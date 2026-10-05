"""Zero-evaluation gate on the actual isolated Slurm CUDA step."""
import argparse
import importlib.metadata
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.final_round_campaign.deployment import CAMPAIGN, controls, digest, read, save
from lab.final_round_campaign.validation import check_environment
from lab.round3_campaign.runtime import capture, check


def execute(root):
    os.umask(0o077)
    root = Path(root).resolve(strict=True)
    manifest, plan, specs = controls(root)
    policy = read(root / 'runtime-policy.json')
    packages = {name: importlib.metadata.version(name) for name in policy['packages']}
    if packages != policy['packages']:
        raise ValueError('installed dependency versions differ')
    runtime = capture(policy)
    save(root / 'infra-smoke/runtime.json', runtime)
    check(runtime, policy)
    check_environment(root, runtime)
    if read(root/'infra-smoke/identity.json') != specs['infra'].identity(runtime['job_id']):
        raise ValueError('infrastructure job differs')
    metadata = dict(packages=packages, python=platform.python_version(),
        executable=sys.executable, runtime_policy_sha256=digest(root/'runtime-policy.json'),
        source_sha256=manifest['source_sha256'], objective_evaluations=0)
    save(root / 'infra-smoke/runtime-metadata.json', metadata)
    memory = subprocess.run(['nvidia-smi', '--id=' + runtime['gpu_pci'],
        '--query-gpu=memory.total', '--format=csv,noheader,nounits'],
        capture_output=True, text=True, check=True, timeout=15).stdout.strip()
    row = dict(schema='learn2design.mlcloud-smoke.v1', status='success',
        task_id=specs['infra'].task_id, experiment=CAMPAIGN, job_id=runtime['job_id'],
        source_sha256=manifest['source_sha256'],
        slurm=dict(nodes=os.environ['SLURM_JOB_NUM_NODES'], tasks=os.environ['SLURM_NTASKS'],
                   cpus_per_node=os.environ.get('SLURM_JOB_CPUS_PER_NODE')),
        cuda_visible_devices=runtime['cuda_visible_devices'].split(','),
        gpu=dict(name=runtime['gpu_name'], uuid=runtime['gpu_uuid'], memory_mib=int(memory),
                 driver_version=runtime['driver_version']), host=socket.gethostname())
    save(root / 'infra-smoke/result.json', row)
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    execute(parser.parse_args().root)

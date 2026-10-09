"""Exact persistent confirmation allocations through the existing Slurm controller."""
from pathlib import Path
from lab.campaigns.slurm_spec import SlurmJobSpec
from .mlcloud_plan import render_batch, retain_plan
from .panel_schedule import assignment

CACHE_ENVIRONMENT = ('JAX_ENABLE_COMPILATION_CACHE=false','PYTHONDONTWRITEBYTECODE=1')


def prepare_plan(output_dir, remote_root, task_id, source, lane):
    assignment(lane,0)
    if (remote_root.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design')
            or not remote_root.name.startswith('exp108-') or '..' in remote_root.parts):
        raise ValueError('invalid exact confirmation deployment root')
    campaign = remote_root/lane/'science'
    spec = SlurmJobSpec(task_id=task_id,experiment='EXP-108-reset-age-confirmation',
        submission_nonce=task_id,cluster='galvani',user='gfh527',account='gehler',
        partition='a100-galvani',qos='normal',job_name=task_id,campaign_dir=campaign,
        stdout_path=campaign/'logs/%j.out',stderr_path=campaign/'logs/%j.err',
        result_path=campaign/'summary.json',source_sha256=source,script_sha256='0'*64,
        nodes=1,tasks=1,gpus=1,cpus=4,memory='32G',time_limit='22:00:00',
        controller_timeout_seconds=93600)
    command = ['/usr/bin/python3','-m','lab.reset_age.panel_runner',
               '--root',str(remote_root),'--source',source,'--lane',lane]
    return retain_plan(output_dir,spec,render_batch(spec,command,remote_root/'repo',CACHE_ENVIRONMENT))

"""One SG replacement with a source-bound aggregate budget and deadline."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex
from lab.final_round_campaign.deployment import PYTHON, IDENTITY, FLAGS, digest, read, save
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch

CAMPAIGN='FINAL-FOUR-SGR-20261001'
REMOTE=Path('/mnt/lustre/work/gehler/gfh527/learn2design/final-four-sgr-20261001-1515')
LANE_SECONDS=52140


def verify_source(root):
    root=Path(root).resolve(strict=True);m=read(root/'source-manifest.json')
    if hashlib.sha256(json.dumps(m['files'],sort_keys=True).encode()).hexdigest()!=m['source_sha256']:
        raise ValueError('source identity differs')
    for name,expected in m['files'].items():
        path=root/name
        if Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink() or digest(path)!=expected:
            raise ValueError('source differs '+name)
    return m


def validate_plan(plan):
    if plan['campaign']!=CAMPAIGN or plan['target']!=dict(IDENTITY,ssh_alias='mlcloud-galvani',remote_root=str(REMOTE),runtime_executable=PYTHON):
        raise ValueError('replacement target differs')
    if plan['resources']!=dict(max_concurrent_gpus=1,lane_allocation_seconds=LANE_SECONDS,
        original_remaining_ceiling_seconds=206100,failed_SG_terminal_seconds=14091,
        original_infrastructure_ceiling_seconds=240,total_max_gpu_seconds=272571,
        aggregate_allocation_ceiling_seconds=275040,approved_cap_seconds=288000):
        raise ValueError('aggregate replacement envelope differs')
    if plan['schedule']!=dict(allocation_latest_start='2026-10-01T16:31:00+00:00',cluster_validation_finish_by='2026-10-02T07:00:00+00:00'):
        raise ValueError('replacement admission deadline differs')
    rows=[plan['assignments'][a] for a in plan['lanes']['SG']['sequence']]
    if [r['arm'] for r in rows]!=['qualification-SGR','J2-SGR','J3-SGR','J4-SGR']:
        raise ValueError('replacement sequence differs')
    if rows[0]['qualification'] is not True or rows[0]['stop_seconds']!=600:
        raise ValueError('replacement qualification differs')
    for row in rows:
        if row['method']!='SG' or row['budget_seconds']!=14400 or row['package_sha256']!=plan['packages']['SG']:
            raise ValueError('replacement assignment differs')
    for row in rows[1:]:
        panel=next(x for x in plan['panel'] if x['case']==row['case'])
        if row['qualification'] or row['stop_seconds']!=14400 or any(row[k]!=panel[k] for k in ('base_hash','topology_seed','optimizer_seed')):
            raise ValueError('replacement common case/horizon differs')
    if sum(r['participant_runtime_cap_seconds']+r['validation_runtime_cap_seconds'] for r in rows)+240!=LANE_SECONDS:
        raise ValueError('replacement stage caps differ')


def draft(source):
    directory=REMOTE/'lanes/SG';nonce=REMOTE.name+'-sg'
    return SlurmJobSpec(task_id=nonce,experiment=CAMPAIGN,submission_nonce=nonce,job_name=nonce,
        **IDENTITY,campaign_dir=directory,stdout_path=directory/'logs/%j.out',stderr_path=directory/'logs/%j.err',
        result_path=directory/'driver/complete.json',source_sha256=source,script_sha256='0'*64,
        nodes=1,tasks=1,gpus=1,cpus=4,memory='32G',time_limit='14:29:00',controller_timeout_seconds=86400)


def render_batch(spec):
    batch=render_smoke_batch(spec,remote_python='/usr/bin/python3',remote_root=REMOTE/'repo').decode()
    batch=batch.replace('set -euo pipefail','#SBATCH --deadline=2026-10-02T09:00:00\n#SBATCH --no-requeue\nset -euo pipefail',1)
    command=[PYTHON,'-I','-B',str(REMOTE/'repo/lab/final_round_replacement/driver.py'),'--root',str(REMOTE)]
    return (batch[:batch.rfind('\nexec ')]+ '\n'+FLAGS+'exec '+shlex.join(command)+'\n').encode()


def controls(root):
    root=Path(root).resolve(strict=True);m=verify_source(root);p=read(root/'plan.json');validate_plan(p)
    source=m['source_sha256'];a=read(root/'authorization.json')
    if a!=dict(campaign=CAMPAIGN,source_sha256=source,authorized=True,allocation_seconds=LANE_SECONDS,uploads=False,retries=0):
        raise ValueError('replacement authorization differs')
    spec=SlurmJobSpec.from_dict(read(root/'lanes/SG/control/spec.json'))
    expected=replace(draft(source),script_sha256=hashlib.sha256(render_batch(draft(source))).hexdigest())
    if spec!=expected or digest(root/'lanes/SG/control/job.sbatch')!=spec.script_sha256:
        raise ValueError('replacement control differs')
    return m,p,{'SG':spec}

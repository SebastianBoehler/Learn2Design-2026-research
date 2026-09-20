"""Exact successful confirmation allocation validation; no scheduler or cleanup calls."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.campaigns.mlcloud_smoke_run import validate_outcome
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.slurm_records import attempt_row, read_submission
from .panel_plan import prepare_plan
from .transport import dependent_plan


def planned(deployment,lane,kind,directory):
    remote=Path(deployment['remote_root']);task=deployment['name']+'-'+lane+'-'+kind
    if kind=='smoke':
        return prepare_smoke_plan(directory,task_id=task,submission_nonce=task,
            cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
            remote_campaign=remote/lane/kind,remote_root=remote/'repo',
            remote_python='/usr/bin/python3',source_sha256=deployment['source'])
    spec=prepare_plan(directory,remote,task,deployment['source'],lane)
    prior=dict(job_id=deployment['lanes'][lane]['smoke_job_id'],cluster='galvani',
        user='gfh527',account='gehler',job_name=deployment['name']+'-'+lane+'-smoke',kind='afterok')
    return dependent_plan(directory,spec,prior)


def elapsed_seconds(value):
    days,clock=value.split('-',1) if '-' in value else ('0',value)
    hours,minutes,seconds=map(int,clock.split(':'))
    if int(days)<0 or hours<0 or not 0<=minutes<60 or not 0<=seconds<60:
        raise ValueError('invalid terminal elapsed duration')
    return int(days)*86400+hours*3600+minutes*60+seconds


def validate_lifecycle(root,deployment):
    read=lambda p:json.loads(p.read_text())
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    accounting=read(root/'accounting.json');results=[]
    if set(accounting)!={lane+'/'+kind for lane in ('a','b') for kind in ('smoke','science')}:
        raise ValueError('confirmation accounting must contain four exact allocations')
    for lane in ('a','b'):
        for kind in ('smoke','science'):
            directory=root/lane/kind;job=deployment['lanes'][lane][kind+'_job_id']
            spec=SlurmJobSpec.from_dict(read(directory/'control/spec.json'))
            with TemporaryDirectory() as temporary:
                expected=planned(deployment,lane,kind,Path(temporary))
                if spec.as_dict()!=expected.as_dict() or sha(directory/'control/job.sbatch')!=expected.script_sha256:
                    raise ValueError('confirmation terminal batch/spec differs from approved plan')
            identity=spec.identity(job)
            if (read(directory/'attempt.json')!=attempt_row(spec)
                    or read_submission(spec,directory/'submission.json')[0]!=job):
                raise ValueError('confirmation held submission evidence mismatch')
            if read(directory/'identity.json')!=identity:
                raise ValueError('confirmation terminal identity mismatch')
            if kind=='science' and spec.script_sha256!=deployment['lanes'][lane]['script_sha256']:
                raise ValueError('confirmation terminal script differs from deployment')
            ended=read(directory/'terminal.json');outcome=read(directory/'outcome.json')
            result=directory/spec.result_path.name;digest=sha(result)
            if ended!=dict(identity,schema='learn2design.slurm-terminal.v1',state='COMPLETED',
                           exit_code='0:0',elapsed=ended['elapsed'],result_sha256=digest):
                raise ValueError('confirmation terminal/result mismatch')
            validate_outcome(outcome,spec)
            if outcome['job_id']!=job or outcome['result_sha256']!=digest or outcome['elapsed']!=ended['elapsed']:
                raise ValueError('confirmation outcome disagrees with terminal result')
            observer=read(root/'observer'/spec.task_id/'state.json')
            if any(observer.get(k)!=v for k,v in dict(task_id=spec.task_id,status='success',exit_code=0,error=None).items()):
                raise ValueError('confirmation observer did not close successfully')
            for suffix in ('out','err'):
                if not (directory/'logs'/f'{job}.{suffix}').is_file():
                    raise ValueError('confirmation terminal logs missing')
            rows=[line.split('|') for line in accounting[lane+'/'+kind].splitlines() if line.split('|')[0]==job]
            if (len(rows)!=1 or len(rows[0])<12 or rows[0][1:5]!=['gfh527','gehler','COMPLETED','0:0']
                    or rows[0][10:12]!=['a100-galvani','normal']):
                raise ValueError('confirmation terminal accounting identity mismatch')
            row=rows[0];seconds=elapsed_seconds(ended['elapsed'])
            tres=dict(item.split('=',1) for item in row[6].split(','))
            if (not 0<=seconds<=elapsed_seconds(spec.time_limit) or int(row[5])!=seconds
                    or any(tres.get(k)!=v for k,v in dict(cpu=str(spec.cpus),node='1',mem=spec.memory).items())
                    or tres.get('gres/gpu')!='1' or tres.get('gres/gpu:a100')!='1'
                    or any(value in ('','Unknown','None') for value in row[7:10])):
                raise ValueError('confirmation allocation resource/time accounting mismatch')
            smoke=read(result) if kind=='smoke' else None
            if smoke is not None and (any(smoke.get(k)!=v for k,v in dict(
                    schema='learn2design.mlcloud-smoke.v1',status='success',task_id=spec.task_id,
                    experiment=spec.experiment,job_id=job).items()) or len(smoke['cuda_visible_devices'])!=1
                    or smoke['gpu']['name']!='NVIDIA A100-PCIE-40GB'
                    or smoke['slurm']['nodes']!='1' or smoke['slurm']['tasks']!='1'):
                raise ValueError('confirmation infrastructure smoke result mismatch')
            results.append(dict(lane=lane,kind=kind,job_id=job,state='COMPLETED',gpu_seconds=seconds,
                node=row[7],started_at=row[8],ended_at=row[9],result_sha256=digest,script_sha256=spec.script_sha256))
    return dict(jobs=results,allocation_gpu_seconds=sum(row['gpu_seconds'] for row in results))

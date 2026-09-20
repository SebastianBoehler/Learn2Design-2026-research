"""Synthetic scheduler lifecycle rows generated from the real prospective batch plans."""
import hashlib
import json
from pathlib import Path
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.reset_age.panel_plan import prepare_plan
from lab.reset_age.transport import dependent_plan


def closure(root):
    name='exp108-confirmation-20260910-094500-aaaaaaaa'
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design')/name
    deployment=dict(name=name,source='a'*64,remote_root=str(remote),lanes={})
    accounting={}
    def save(path,row):
        path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(row))
    for lane,start in [('a',101),('b',103)]:
        deployment['lanes'][lane]=dict(smoke_job_id=str(start),science_job_id=str(start+1))
        for kind,job in [('smoke',start),('science',start+1)]:
            directory=root/lane/kind;task=name+'-'+lane+'-'+kind
            if kind=='smoke':
                spec=prepare_smoke_plan(directory/'control',task_id=task,submission_nonce=task,
                    cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
                    remote_campaign=remote/lane/kind,remote_root=remote/'repo',
                    remote_python='/usr/bin/python3',source_sha256='a'*64)
            else:
                spec=prepare_plan(directory/'control',remote,task,'a'*64,lane)
                prior=dict(job_id=str(start),cluster='galvani',user='gfh527',account='gehler',
                           job_name=name+'-'+lane+'-smoke',kind='afterok')
                spec=dependent_plan(directory/'control',spec,prior)
                deployment['lanes'][lane]['script_sha256']=spec.script_sha256
            identity=spec.identity(str(job));save(directory/'identity.json',identity)
            save(directory/'attempt.json',dict(schema='learn2design.slurm-attempt.v2',spec=spec.as_dict()))
            save(directory/'submission.json',dict(identity,schema='learn2design.slurm-submission.v1',acknowledgement='sbatch'))
            result=dict(status='success',source='a'*64,rows=[],promotion_authorized=False,
                        confirmation_gate_passed=False) if kind=='science' else dict(
                schema='learn2design.mlcloud-smoke.v1',status='success',task_id=task,
                experiment=spec.experiment,job_id=str(job),cuda_visible_devices=['0'],
                slurm=dict(nodes='1',tasks='1'),gpu=dict(name='NVIDIA A100-PCIE-40GB'))
            result_path=directory/spec.result_path.name;save(result_path,result)
            digest=hashlib.sha256(result_path.read_bytes()).hexdigest()
            seconds=75600 if kind=='science' else 2
            elapsed='21:00:00' if kind=='science' else '00:00:02'
            save(directory/'terminal.json',dict(identity,schema='learn2design.slurm-terminal.v1',
                state='COMPLETED',exit_code='0:0',elapsed=elapsed,result_sha256=digest))
            save(directory/'outcome.json',dict(identity,schema='learn2design.slurm-controller-outcome.v1',
                status='success',state='COMPLETED',exit_code='0:0',elapsed=elapsed,result_sha256=digest))
            save(root/'observer'/task/'state.json',dict(task_id=task,status='success',exit_code=0,error=None))
            for suffix in ('out','err'):
                path=directory/'logs'/f'{job}.{suffix}';path.parent.mkdir(exist_ok=True);path.write_text('')
            tres=f'cpu={spec.cpus},gres/gpu=1,gres/gpu:a100=1,mem={spec.memory},node=1'
            begin='2026-09-10T09:30:00' if kind=='science' else '2026-09-10T09:29:58'
            end='2026-09-11T06:30:00' if kind=='science' else '2026-09-10T09:30:00'
            accounting[lane+'/'+kind]=f'{job}|gfh527|gehler|COMPLETED|0:0|{seconds}|{tres}|galvani-cn1|{begin}|{end}|a100-galvani|normal\n'
    save(root/'accounting.json',accounting)
    return deployment


def full_closure(root):
    from lab.tests.panel_results import endpoints
    from lab.reset_age.panel_pair import validate_pair
    deployment=closure(root)
    (root/'jobs.json').write_text(json.dumps(dict(source='a'*64,jobs={'a':'102','b':'104'})))
    results=[]
    for index in range(5):
        directories=endpoints(root,index)
        result=validate_pair(directories,'a'*64,1000001+index,'b'*64);results.append(result)
        for directory in directories.values():
            (directory/'paired-validation.json').write_text(json.dumps(result))
    summary=dict(status='success',source='a'*64,rows=results,
                 confirmation_gate_passed=True,promotion_authorized=False)
    for lane in ('a','b'):
        directory=root/lane/'science';path=directory/'summary.json';path.write_text(json.dumps(summary))
        digest=hashlib.sha256(path.read_bytes()).hexdigest()
        for name in ('terminal.json','outcome.json'):
            path=directory/name;row=json.loads(path.read_text());row['result_sha256']=digest
            path.write_text(json.dumps(row))
    return deployment,{1000001+i:'b'*64 for i in range(5)}

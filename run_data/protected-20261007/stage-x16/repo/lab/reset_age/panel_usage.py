"""One-time confirmation allocation accounting after verified terminal capture and cleanup."""
import argparse
import copy
import fcntl
import hashlib
import json
from pathlib import Path
from lab.campaigns.durable_json import write_json_durable
from lab.public_reference.identity import ROOT
from .panel_capture import registered
from .panel_evidence import validate_capture


def apply_usage(usage,deployment,jobs,evidence,cleanup):
    expected={deployment['lanes'][lane][kind+'_job_id'] for lane in ('a','b') for kind in ('smoke','science')}
    if len(jobs)!=4 or {row['job_id'] for row in jobs}!=expected:
        raise ValueError('confirmation accounting needs all four exact jobs')
    result=copy.deepcopy(usage)
    for job in jobs:
        if (job['lane'] not in ('a','b') or job['kind'] not in ('smoke','science')
                or deployment['lanes'][job['lane']][job['kind']+'_job_id']!=job['job_id']
                or type(job['gpu_seconds']) is not int
                or not 0<=job['gpu_seconds']<=(79200 if job['kind']=='science' else 300)):
            raise ValueError('confirmation debit identity or elapsed seconds invalid')
        row=dict(experiment='EXP-108-'+job['lane']+'-'+job['kind'],provider='MLCloud-Galvani',
            resource_id=job['job_id'],allocated_gpu_hours_accounted=job['gpu_seconds']/3600,
            accounting_basis=f"terminal exact Slurm elapsed{job['gpu_seconds']}s on one GPU",
            status='completed-validated-cleaned',source=deployment['source'],
            evidence=evidence,cleanup_evidence=cleanup)
        matches=[entry for entry in result['entries'] if entry.get('provider')==row['provider']
                 and entry.get('resource_id')==row['resource_id']]
        if matches and matches!=[row]:
            raise ValueError('existing confirmation debit differs; do not charge twice')
        if not matches:result['entries'].append(row)
    sciences={deployment['lanes'][lane]['science_job_id'] for lane in ('a','b')}
    remaining=[]
    for allocation in result.get('active_allocations',[]):
        if allocation.get('science_job_id') in sciences:
            if (allocation.get('source')!=deployment['source']
                    or allocation.get('remote_root')!=deployment['remote_root']):
                raise ValueError('active confirmation reservation identity differs')
        else:remaining.append(allocation)
    result['active_allocations']=remaining
    return result


def record_usage(index):
    record=json.loads(index.read_text());deployment=record['deployment'];registered(deployment)
    local=Path(deployment['local_root'])
    receipt_path=local/'cleanup.json';receipt=json.loads(receipt_path.read_text())
    intent=json.loads((local/'cleanup-intent.json').read_text())
    validation=local/'terminal-validation.json'
    if hashlib.sha256(validation.read_bytes()).hexdigest()!=intent['validation_sha256']:
        raise ValueError('retained terminal validation changed after cleanup intent')
    report=validate_capture(index,terminal=True)
    if json.loads(validation.read_text())!=report:
        raise ValueError('revalidated confirmation evidence differs from cleanup evidence')
    if (receipt['removed_root']!=deployment['remote_root'] or receipt['source']!=deployment['source']
            or receipt['job_ids']!=sorted(row['job_id'] for row in report['lifecycle']['jobs'])
            or receipt['retained_inventory_sha256']!=record['hashes_sha256']
            or receipt['queue_exclusion_verified'] is not True or receipt['remaining_campaign_bytes']!=0):
        raise ValueError('confirmation cleanup receipt does not bind terminal accounting')
    usage_path=ROOT/'lab/round2_usage.json'
    lock_path=ROOT/'run_data/round2/usage.lock'
    lock_path.parent.mkdir(parents=True,exist_ok=True)
    with lock_path.open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        prior=json.loads(usage_path.read_text())
        result=apply_usage(prior,deployment,report['lifecycle']['jobs'],
            str(validation.relative_to(ROOT)),str(receipt_path.relative_to(ROOT)))
        if result!=prior:write_json_durable(usage_path,result)
    return dict(job_ids=receipt['job_ids'],allocation_gpu_seconds=report['lifecycle']['allocation_gpu_seconds'])


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('capture',type=Path)
    print(json.dumps(record_usage(parser.parse_args().capture),indent=2))

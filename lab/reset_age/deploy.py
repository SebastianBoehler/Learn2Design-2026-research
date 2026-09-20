"""Freeze and dispatch one authorized lane; existing pointers prohibit retries."""
import argparse
from datetime import datetime
from zoneinfo import ZoneInfo
import hashlib
from pathlib import Path
import shlex
import tarfile
from lab.public_reference.identity import ROOT, source_paths, fingerprint, require_source
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from .mlcloud_plan import prepare_plan
from .protocol import Contract
from .deadline import require_score_admission
from .transport import ssh, send, save, publish, dependent_plan, dispatch


def deploy(stage, topology):
    Contract(stage).run_methods(topology)
    require_score_admission(stage,0)
    exp = {'diagnostic':'exp106','development':'exp107','mixed-development':'exp109','submission-comparison':'exp112'}[stage]
    pointer = ROOT/f'run_data/{exp}/latest-{topology}.json'
    if pointer.exists():
        raise FileExistsError('existing deployment: reconcile exact task; never resubmit')
    source = fingerprint()
    require_source(source)
    if stage in ('mixed-development','submission-comparison'):
        import json
        freeze = json.loads((ROOT/f'run_data/{exp}/campaign-freeze.json').read_text())
        if freeze['source'] != source or freeze['topologies'] != list(Contract(stage).TOPOLOGIES):
            raise ValueError('mixed campaign freeze differs from launch')
        for name in ('metadata', 'prior-use-audit'):
            if hashlib.sha256((ROOT/f'run_data/{exp}/{name}.json').read_bytes()).hexdigest() != freeze[name+'_sha256']:
                raise ValueError('mixed campaign preparation evidence changed')
    if stage == 'submission-comparison':
        from .submission_admission import require_development
        require_development(Path(freeze['development_capture']),freeze['development_capture_sha256'])
        usage=json.loads(Path(freeze['usage_ledger']).read_text())
        active=usage['active_allocations']
        if len(active)>=2 or any(a.get('science_job_id') in ('2865285','2865287') for a in active):
            raise ValueError('development reservations not released or two lanes occupied')
    name = f'{exp}-{stage}{topology}-'+datetime.now(ZoneInfo('Europe/Berlin')).strftime(
        '%Y%m%d-%H%M%S')+'-'+source[:8]
    local = ROOT/f'run_data/{exp}'/name
    local.mkdir(parents=True,exist_ok=False)
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design')/name
    preflight = ssh('set -euo pipefail; test "$(id -un)" = gfh527; '
        'LIVE_CLUSTER=$(scontrol show config | awk -F= '\
        "'/^ClusterName/{gsub(/ /,\"\",$2); print $2}'); "
        'test "$LIVE_CLUSTER" = galvani; command -v timeout; '
        'sacctmgr show associations user=gfh527 format=Cluster,Account,User,Partition,QOS; '
        'scontrol show partition a100-galvani; sinfo -p a100-galvani; '
        'sshare -A gehler -u gfh527 -l; squeue -u gfh527')
    (local/'preflight.txt').write_bytes(preflight)
    paths = set(source_paths()) | {ROOT/'lab/__init__.py'}
    with tarfile.open(local/'source.tar.gz','w:gz') as archive:
        for path in sorted(paths):
            archive.add(path,arcname=str(path.relative_to(ROOT)),recursive=False)
    manifest = {str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                for p in sorted(paths)}
    save(local/'source-manifest.json',manifest)
    row = dict(name=name,source=source,stage=stage,topology=topology,
        local_root=str(local),remote_root=str(remote),
        archive_sha256=hashlib.sha256((local/'source.tar.gz').read_bytes()).hexdigest())
    save(local/'deployment.json',row)
    publish(pointer,row,initial=True)
    ssh('set -euo pipefail; umask 077; mkdir '+str(remote)+'; mkdir -p '+' '.join(
        str(remote/p) for p in ['repo','smoke/control','smoke/logs','science/control','science/logs']))
    for name in ['source.tar.gz','source-manifest.json']:
        send(local/name,remote/name)
    verify = '''from pathlib import Path
import tarfile,json,hashlib,sys
r=Path(%r)
with tarfile.open(r/'source.tar.gz') as t:t.extractall(r/'repo',filter='data')
for n,h in json.loads((r/'source-manifest.json').read_text()).items():
    assert hashlib.sha256((r/'repo'/n).read_bytes()).hexdigest()==h
sys.path.insert(0,str(r/'repo'))
from lab.public_reference.identity import require_source
require_source(%r)
''' % (str(remote),source)
    ssh('/usr/bin/python3 -c '+shlex.quote(verify))
    smoke = prepare_smoke_plan(local/'smoke/control',task_id=row['name']+'-smoke',
        submission_nonce=row['name']+'-smoke',cluster='galvani',user='gfh527',account='gehler',
        partition='a100-galvani',qos='normal',remote_campaign=remote/'smoke',
        remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256=source)
    identity = dispatch(local/'smoke',remote,smoke)
    row['smoke_job_id'] = identity['job_id']
    save(local/'deployment.json',row)
    publish(pointer,row)
    prior = {k:identity[k] for k in ['job_id','cluster','user','account','job_name']}
    prior['kind'] = 'afterok'
    science = prepare_plan(local/'science/control',remote,row['name']+'-science',
                           source,topology,stage)
    science = dependent_plan(local/'science/control',science,prior)
    identity = dispatch(local/'science',remote,science)
    row.update(science_job_id=identity['job_id'],script=science.script_sha256)
    save(local/'deployment.json',row)
    publish(pointer,row)
    return row


def main():
    import json
    parser = argparse.ArgumentParser()
    parser.add_argument('--stage',choices=('diagnostic','development','mixed-development','submission-comparison'),required=True)
    parser.add_argument('--topology',type=int,required=True)
    args = parser.parse_args()
    print(json.dumps(deploy(args.stage,args.topology),indent=2))


if __name__ == '__main__':
    main()

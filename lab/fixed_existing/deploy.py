"""Submit one bounded successor graph; preserve all predecessor jobs and results."""
from datetime import datetime,timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.reset_age.transport import ssh,send,dependent_plan
from lab.public_panel.deploy import preflight
from lab.proposal_followup.deploy import spec_from,launch_exact,prior
from .protocol import ROOT,RUN,enough_time
from .plan import prepare,smoke_plan
from .budget import predecessors,reserve


def deploy():
    if not enough_time():raise ValueError('too late for complete single-arm run')
    prep=json.loads((RUN/'preparation.json').read_text());local=Path(prep['local_root']);source=prep['source']
    if json.loads((local/'tests.json').read_text())['exit_code']!=0:raise ValueError('tests failed')
    manifest=json.loads((local/'manifest.json').read_text())
    if any(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h for n,h in manifest.items()):raise ValueError('source drift')
    preflight(local);budget=predecessors(local)
    runtime=json.loads((ROOT/'lab/correlated_proposals/runtime.json').read_text());python=runtime['python']
    code='import importlib.metadata as m,json;print(json.dumps({n:m.version(n) for n in '+repr(list(runtime['versions']))+'}))'
    versions=json.loads(ssh(shlex.join([python,'-c',code])))
    if versions!=runtime['versions']:raise ValueError('runtime version drift')
    if not (local/'runtime-versions.json').exists():frozen(local/'runtime-versions.json',versions)
    pointer=RUN/'deployment.json'
    if pointer.exists():
        row=json.loads(pointer.read_text())
        if row['source']!=source or row['local_root']!=str(local):raise ValueError('another deployment reserved')
    else:
        name='fixed-existing-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
        row=dict(name=name,source=source,local_root=str(local),remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name,jobs={})
        frozen(pointer,row)
    reserve(row,budget);remote=Path(row['remote_root']);name=row['name']
    if not (local/'uploaded.json').exists():
        dirs=['repo']+[f'{a}/{b}' for a in ('science','smoke') for b in ('control','logs')]
        ssh('set -euo pipefail; umask 077; mkdir -p '+shlex.join([str(remote/d) for d in dirs]))
        for file in ('source.tar.gz','manifest.json'):send(local/file,remote/file)
        code=('import tarfile,json,hashlib;from pathlib import Path;r=Path('+repr(str(remote))+');'
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
            'm=json.loads((r/"manifest.json").read_text());'
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
        ssh(shlex.join(['/usr/bin/python3','-c',code]))
        frozen(local/'uploaded.json',dict(source=source,remote_root=str(remote)))

    def record(key,identity):
        row['jobs'][key]=identity['job_id'];save(pointer,row);save(local/'dispatch-progress.json',row);reserve(row,budget)

    target=local/'smoke/control'
    if target.exists():smoke=spec_from(target)
    else:
        smoke=smoke_plan(target,task_id=name+'-smoke',submission_nonce=name+'-smoke',
            cluster='galvani',user='gfh527',account='gehler',partition='a100-galvani',qos='normal',
            remote_campaign=remote/'smoke',remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256=source)
    ident=launch_exact(target.parent,remote,smoke);record('smoke',ident)
    target=local/'science/control'
    if target.exists():spec=spec_from(target)
    else:
        spec=prepare(target,remote,name+'-science',source,python)
        spec=dependent_plan(target,spec,prior(ident))
    ident=launch_exact(target.parent,remote,spec);record('science',ident)
    if not (local/'dispatched.json').exists():frozen(local/'dispatched.json',row)
    print(json.dumps(row,indent=2))


if __name__=='__main__':deploy()

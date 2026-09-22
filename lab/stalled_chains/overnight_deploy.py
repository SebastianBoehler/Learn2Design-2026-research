"""Queue the single-GPU full pair behind the exact existing pilot allocation."""
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.reset_age.transport import ssh, send, dispatch, dependent_plan, save
from .deploy import ROOT, prepare, science_plan
from .overnight import PILOT, PILOT_SOURCE

RUN = ROOT/'run_data/stalled-chains-overnight'


def after_pilot(local, spec, predecessor):
    if (predecessor['job_id'] != '2900124' or predecessor['source_sha256'] != PILOT_SOURCE
            or any(predecessor[k] != getattr(spec,k) for k in ('cluster','user','account'))):
        raise ValueError('overnight predecessor differs')
    prior = {k:predecessor[k] for k in ('job_id','cluster','user','account','job_name')}
    prior['kind'] = 'afterany'
    raw = (local/'job.sbatch').read_bytes()
    if b'#SBATCH --dependency' in raw:
        raise ValueError('dependency already installed')
    raw = raw.replace(b'set -euo pipefail',
        b'#SBATCH --dependency=afterany:2900124\n'
        b'#SBATCH --deadline=2026-09-21T03:00:00\n'
        b'#SBATCH --kill-on-invalid-dep=yes\nset -euo pipefail', 1)
    spec = replace(spec, script_sha256=hashlib.sha256(raw).hexdigest())
    spec.validate()
    (local/'job.sbatch').write_bytes(raw)
    save(local/'spec.json', spec.as_dict())
    frozen(local/'prerequisite.json', prior)
    return spec


def launch():
    local, source = prepare(run=RUN)
    from lab.public_panel.deploy import preflight
    preflight(local)
    zone = ssh('date +%z').decode().strip()
    if zone != '+0200':
        raise ValueError('scheduler timezone differs from frozen deadline')
    frozen(local/'deadline-zone.json', dict(offset=zone, deadline='2026-09-21T03:00:00',
                                           shanghai='2026-09-21T09:00:00+08:00'))
    predecessor = json.loads(ssh('cat '+shlex.quote(str(PILOT/'science/identity.json'))))
    if predecessor['job_id'] != '2900124' or predecessor['source_sha256'] != PILOT_SOURCE:
        raise ValueError('pilot changed')
    frozen(local/'predecessor.json', predecessor)
    runtime = json.loads((ROOT/'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    code = ('import importlib.metadata as m,json;print(json.dumps({n:m.version(n) for n in '
            + repr(list(runtime['versions'])) + '}))')
    versions = json.loads(ssh(shlex.join([python,'-c',code])))
    if versions != runtime['versions']:
        raise ValueError('pinned runtime versions differ')
    frozen(local/'runtime-versions.json', versions)
    name = 'stalled-overnight-'+datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design')/name
    row = dict(name=name, source=source, local_root=str(local), remote_root=str(remote), jobs={})
    frozen(RUN/'deployment.json', row)
    ssh('set -euo pipefail; umask 077; mkdir '+shlex.quote(str(remote))+'; mkdir -p '+
        shlex.join([str(remote/p) for p in ('repo','smoke/control','smoke/logs',
                                          'science/control','science/logs')]))
    for name in ('source.tar.gz','manifest.json'):
        send(local/name, remote/name)
    code = ('import tarfile,json,hashlib;from pathlib import Path;r=Path('+repr(str(remote))+');'
        'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
        'm=json.loads((r/"manifest.json").read_text());'
        'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
    ssh(shlex.join(['/usr/bin/python3','-c',code]))
    gate = prepare_smoke_plan(local/'smoke/control', task_id=row['name']+'-gate',
        submission_nonce=row['name']+'-gate', cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', remote_campaign=remote/'smoke',
        remote_root=remote/'repo', remote_python='/usr/bin/python3', source_sha256=source)
    gate = after_pilot(local/'smoke/control', gate, predecessor)
    identity = dispatch(local/'smoke', remote, gate)
    row['jobs']['infrastructure'] = identity['job_id']
    frozen(local/'gate-dispatched.json', row)
    spec = science_plan(local/'science/control', remote, row['name']+'-science',
                        source, python, overnight=True)
    dependency = {k:identity[k] for k in ('job_id','cluster','user','account','job_name')}
    dependency['kind'] = 'afterok'
    identity = dispatch(local/'science', remote,
        dependent_plan(local/'science/control', spec, dependency))
    row['jobs']['science'] = identity['job_id']
    frozen(local/'dispatched.json', row)
    print(json.dumps(row, indent=2), flush=True)


if __name__ == '__main__':
    launch()

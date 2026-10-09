"""Seal-gated, non-retrying dispatch of the two exact persistent confirmation lanes."""
from datetime import datetime
import json
from pathlib import Path
import shlex
from zoneinfo import ZoneInfo
from lab.public_reference.identity import ROOT, fingerprint, require_source
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from .panel_archive import freeze, preflight, upload
from .panel_plan import prepare_plan
from .panel_schedule import require_remaining
from .panel_seal import require_seal
from .transport import ssh, save, publish, dependent_plan, dispatch


def launch_lanes(local, remote, row, pointer):
    for lane in ('a','b'):
        smoke = prepare_smoke_plan(local/lane/'smoke/control',task_id=row['name']+'-'+lane+'-smoke',
            submission_nonce=row['name']+'-'+lane+'-smoke',cluster='galvani',user='gfh527',
            account='gehler',partition='a100-galvani',qos='normal',remote_campaign=remote/lane/'smoke',
            remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256=row['source'])
        identity = dispatch(local/lane/'smoke',remote,smoke)
        row['lanes'][lane] = dict(smoke_job_id=identity['job_id'])
        save(local/'deployment.json',row);publish(pointer,row)
        prior = {k:identity[k] for k in ('job_id','cluster','user','account','job_name')}
        prior['kind'] = 'afterok'
        directory = local/lane/'science/control'
        science = prepare_plan(directory,remote,row['name']+'-'+lane+'-science',row['source'],lane)
        science = dependent_plan(directory,science,prior)
        identity = dispatch(local/lane/'science',remote,science)
        row['lanes'][lane].update(science_job_id=identity['job_id'],script_sha256=science.script_sha256)
        save(local/'deployment.json',row);publish(pointer,row)
    jobs = dict(source=row['source'],jobs={lane:row['lanes'][lane]['science_job_id'] for lane in ('a','b')})
    frozen(local/'jobs.json',jobs)
    code = ('from pathlib import Path; import json,sys; '
        f'sys.path.insert(0,{str(remote/"repo")!r}); '
        'from lab.campaigns.durable_artifacts import write_json_durable_no_clobber; '
        f'write_json_durable_no_clobber(Path({str(remote/"jobs.json")!r}),json.loads({json.dumps(jobs)!r}))')
    ssh('/usr/bin/python3 -c '+shlex.quote(code))


def deploy():
    require_seal()
    pointer = ROOT/'run_data/exp108/latest.json'
    if pointer.exists():
        raise FileExistsError('existing confirmation deployment; reconcile exact jobs, never resubmit')
    require_remaining(0,datetime.now().astimezone())
    source = fingerprint();require_source(source)
    name = 'exp108-confirmation-'+datetime.now(ZoneInfo('Europe/Berlin')).strftime('%Y%m%d-%H%M%S')+'-'+source[:8]
    local = ROOT/'run_data/exp108'/name
    local.mkdir(parents=True,exist_ok=False,mode=0o700)
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design')/name
    archive_sha256 = freeze(local,source)
    preflight(local)
    row = dict(name=name,source=source,local_root=str(local),remote_root=str(remote),
               stage='confirmation',archive_sha256=archive_sha256,lanes={})
    save(local/'deployment.json',row);publish(pointer,row,initial=True)
    upload(local,remote,source)
    launch_lanes(local,remote,row,pointer)
    return row


if __name__ == '__main__':
    print(json.dumps(deploy(),indent=2))

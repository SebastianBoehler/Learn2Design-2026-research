"""Freeze a new SG package and controller without changing original campaign bytes."""
from dataclasses import replace
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import zipfile
from lab.final_round_replacement.deployment import (
    CAMPAIGN,REMOTE,PYTHON,IDENTITY,LANE_SECONDS,digest,read,save,draft,render_batch,controls)
from lab.final_round_campaign.deployment import controls as original_controls

ROOT=Path(__file__).resolve().parents[2]
PARENT=ROOT/'run_data/final-four-20261001/frozen-v2'


def encoded(row):return (json.dumps(row,indent=2,allow_nan=False)+'\n').encode()


def package(output):
    path=PARENT/'packages/SG.zip'
    with zipfile.ZipFile(path) as z:
        identity=json.loads(z.read('SCIENTIFIC_IDENTITY.json'))
        original={n:z.read(n) for n in z.namelist() if n!='SCIENTIFIC_IDENTITY.json'}
    if {n:hashlib.sha256(b).hexdigest() for n,b in original.items()}!=identity['members']:
        raise ValueError('parent SG members differ')
    policy=original['lab/final_round_sg/policy.py'].decode();anchor='from . import geometry, records'
    if policy.count(anchor)!=1:raise ValueError('repair import anchor differs')
    original['lab/final_round_sg/policy.py']=policy.replace(anchor,
        'from lab.final_round_sg_repair import geometry\nfrom . import records',1).encode()
    for p in sorted((ROOT/'lab/final_round_sg_repair').glob('*.py')):
        original[p.relative_to(ROOT).as_posix()]=p.read_bytes()
    hashes={n:hashlib.sha256(b).hexdigest() for n,b in sorted(original.items())}
    new=dict(identity,members=hashes,source_sha256=hashlib.sha256(encoded(hashes)).hexdigest(),
        repair=dict(parent_SG_zip_sha256=digest(path),variant='SGR',
            change='Unsafe LP candidates are explicitly rejected with residual/vector receipt; no trial, no relaxed bound. Solver errors still fail.',
            retained_native_fork=True))
    original['SCIENTIFIC_IDENTITY.json']=encoded(new)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as z:
        for name,data in sorted(original.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,10,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o644<<16;z.writestr(info,data)
    return digest(output)


def prepare(output):
    output=Path(output).resolve();m,old,specs=original_controls(PARENT)
    if output.exists():raise FileExistsError('replacement freeze exists')
    output.mkdir(parents=True,mode=0o700);(output/'packages').mkdir(mode=0o700)
    sha=package(output/'packages/SG.zip')
    assignments={}
    qual=dict(old['assignments']['qualification-SG'],arm='qualification-SGR',package_sha256=sha)
    assignments[qual['arm']]=qual
    for case in ('J2','J3','J4'):
        row=dict(old['assignments'][case+'-SG'],arm=case+'-SGR',package_sha256=sha)
        assignments[row['arm']]=row
    plan=dict(campaign=CAMPAIGN,created_at=datetime.now(timezone.utc).isoformat(),
        target=dict(IDENTITY,ssh_alias='mlcloud-galvani',remote_root=str(REMOTE),runtime_executable=PYTHON),
        parent_campaign=old['campaign'],parent_source_sha256=m['source_sha256'],method_variant='SGR',
        authority='User October 1: Let’s start a 4th replacement lane then again so we make use of the time and get signal in',
        resources=dict(max_concurrent_gpus=1,lane_allocation_seconds=LANE_SECONDS,
            original_remaining_ceiling_seconds=206100,failed_SG_terminal_seconds=14091,
            original_infrastructure_ceiling_seconds=240,total_max_gpu_seconds=272571,
            aggregate_allocation_ceiling_seconds=275040,approved_cap_seconds=288000),
        schedule=dict(allocation_latest_start='2026-10-01T16:31:00+00:00',cluster_validation_finish_by='2026-10-02T07:00:00+00:00'),
        panel=old['panel'],selection='Prospective J2/J3/J4 from the original outcome-blind panel, preserving initial optimizer seeds; excludes previously observed J1.',
        packages={'SG':sha},assignments=assignments,lanes={'SG':{'sequence':list(assignments)}},
        analysis='Keep original SG failure separate; pair repaired SGR with original N/B initial seeds on common complete J2/J3/J4 only. No repaired/old SG pooling.',
        automatic_retries=0,remote_cleanup=False,uploads=False)
    members={n:(PARENT/n).read_bytes() for n in m['files'] if n.startswith('repo/')}
    for p in sorted((ROOT/'lab/final_round_replacement').glob('*.py')):
        members['repo/'+p.relative_to(ROOT).as_posix()]=p.read_bytes()
    members['plan.json']=encoded(plan)
    for n in ('runtime-policy.json','context-receipt.json'):members[n]=(PARENT/n).read_bytes()
    members['parent-source-manifest.json']=(PARENT/'source-manifest.json').read_bytes()
    failed=ROOT/'run_data/final-four-20261001/failed-stage-retention/20261001T122706.624165Z/accounting.json'
    accounting=read(failed)
    if accounting['row']['JobIDRaw']!='2932138' or accounting['row']['State']!='FAILED' or int(accounting['row']['ElapsedRaw'])!=14091:
        raise ValueError('terminal budget receipt differs')
    members['parent-SG-accounting.json']=failed.read_bytes()
    for arm,row in assignments.items():members['assignments/'+arm+'.json']=encoded(row)
    for n,data in members.items():
        p=output/n;p.parent.mkdir(parents=True,mode=0o700,exist_ok=True);p.write_bytes(data);p.chmod(0o600)
    files={n:hashlib.sha256(b).hexdigest() for n,b in sorted(members.items())}
    files['packages/SG.zip']=sha
    source=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    save(output/'source-manifest.json',dict(source_sha256=source,files=files))
    save(output/'authorization.json',dict(campaign=CAMPAIGN,source_sha256=source,authorized=True,allocation_seconds=LANE_SECONDS,uploads=False,retries=0))
    spec=draft(source);batch=render_batch(spec);spec=replace(spec,script_sha256=hashlib.sha256(batch).hexdigest());spec.validate()
    control=output/'lanes/SG/control';control.mkdir(parents=True,mode=0o700)
    (control/'job.sbatch').write_bytes(batch);save(control/'spec.json',spec.as_dict())
    save(output/'deployment.json',dict(campaign=CAMPAIGN,source_sha256=source,tasks={'SG':spec.as_dict()},
        required_remote_directories=[str(p) for p in (REMOTE,REMOTE/'lanes/SG',REMOTE/'lanes/SG/logs',REMOTE/'lanes/SG/control')]))
    controls(output)
    return dict(source_sha256=source,package_sha256=sha,allocation_seconds=LANE_SECONDS,remote_root=str(REMOTE))

"""Freeze an independent MTB lane with retained, source-bound controller lineage."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from lab.final_round_campaign.package import ROOT,encoded
from lab.gradient_de_campaign.controls import verify_source as verify_parent
from .contract import (CAMPAIGN,TARGET,FINISH,SCIENCE_FINISH,LATEST,LANE_SECONDS,
    GPU_SECONDS,CONTROLLER_SECONDS,HUMAN_QUOTE,authority,validate_plan,read,save,digest)
from .controls import prepare_controls

PARENT=ROOT/'run_data/gade-20261005/retained-v1'
PARENT_SOURCE='f7180248127fe1ea55a619d48cbeb2f866f074880eccad1e55a1095b7f2f1d97'


def build_plan(contexts,package_sha256):
    cases,qualification=contexts['cases'],contexts['qualification']
    assignments,sequence={},[]
    for index,base in enumerate([qualification,*cases]):
        name='MTB-Q' if index==0 else f'MTB-S{index}'
        q=index==0
        row={key:base[key] for key in ('case','topology_seed','optimizer_seed','base_hash')}
        row.update(arm=name,method='MTB',qualification=q,budget_seconds=14400,
            stop_seconds=600 if q else 14400,
            participant_runtime_cap_seconds=1440 if q else 16200,
            validation_runtime_cap_seconds=60 if q else 600,package_sha256=package_sha256)
        assignments[name]=row;sequence.append(name)
    plan=dict(campaign=CAMPAIGN,target=TARGET,finish_by=FINISH,assignments=assignments,
        waves=dict(W1=dict(panel=cases,previous=None,finish_by=SCIENCE_FINISH,
            slots=dict(P0=dict(role='MTB',sequence=sequence,allocation_seconds=LANE_SECONDS,latest_start=LATEST)))),
        resources=dict(max_concurrent_gpus=1,combined_max_concurrent_gpus=6,
            max_allocated_gpu_seconds=GPU_SECONDS,controller_seconds=CONTROLLER_SECONDS,
            cpus_per_lane=4,memory_per_lane='32G'),packages=dict(MTB=package_sha256),
        authority=dict(authorized=True,human_quote=HUMAN_QUOTE),
        automatic_retries=0,automatic_replacements=0,uploads=False,remote_cleanup=False,
        analysis=contexts['analysis'])
    validate_plan(plan)
    return plan


def check_contexts(contexts):
    rows=read(ROOT/'run_data/october3-20261003/retained-v3/plan.json')['assignments'].values()
    for base in contexts['cases']:
        matches=[r for r in rows if r['method']=='N' and not r['qualification']
                 and all(r[k]==base[k] for k in ('case','topology_seed','optimizer_seed','base_hash'))]
        if len(matches)!=1:raise ValueError('missing exact historical N context: '+base['case'])
    q=contexts['qualification']
    if q['entry_eval_count']!=0 or q['source_power_count']!=10:
        raise ValueError('own zero-evaluation ten-source qualification differs')


def prepare(output,package,contexts):
    output=Path(output).resolve()
    package,contexts=Path(package).resolve(strict=True),Path(contexts).resolve(strict=True)
    context=read(contexts);plan=build_plan(context,digest(package));check_contexts(context)
    parent=verify_parent(PARENT)
    if parent['source_sha256']!=PARENT_SOURCE:raise ValueError('retained controller lineage differs')
    members={n:(PARENT/n).read_bytes() for n in parent['files'] if n.startswith('repo/')
             and not n.startswith(('repo/lab/gradient_de_campaign/','repo/lab/gradient_de_method/'))
             and n!='repo/lab/gradient_de_validation.py'}
    for folder in ('trust_basin_campaign','trust_basin_method'):
        for path in sorted((ROOT/'lab'/folder).glob('*.py')):
            members['repo/'+path.relative_to(ROOT).as_posix()]=path.read_bytes()
    for name in ('trust_basin_package','trust_basin_validation'):
        path=ROOT/'lab'/(name+'.py');members['repo/lab/'+path.name]=path.read_bytes()
    with zipfile.ZipFile(package) as archive:
        identity=json.loads(archive.read('SCIENTIFIC_IDENTITY.json'))
        if identity['method']!='MTB':raise ValueError('package contains another method')
        members['repo/lab/__init__.py']=archive.read('lab/__init__.py')
        for name,expected in identity['members'].items():
            data=archive.read(name)
            if hashlib.sha256(data).hexdigest()!=expected:raise ValueError('participant member differs')
            if name.startswith('lab/') and members.get('repo/'+name)!=data:
                raise ValueError('participant/replay execution source differs: '+name)
    members.update({'plan.json':encoded(plan),'context-receipt.json':contexts.read_bytes(),
        'preregistration.md':(ROOT/'docs/research/review-20261006/sixth-lane-protocol.md').read_bytes(),
        'runtime-policy.json':(PARENT/'runtime-policy.json').read_bytes(),
        'packages/MTB.zip':package.read_bytes()})
    for name,row in plan['assignments'].items():members['assignments/'+name+'.json']=encoded(row)
    files={n:hashlib.sha256(data).hexdigest() for n,data in sorted(members.items())}
    source=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    output.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,data in members.items():
        path=output/name;path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        path.write_bytes(data);path.chmod(0o600)
    save(output/'source-manifest.json',dict(source_sha256=source,files=files))
    save(output/'authorization.json',authority(source));prepare_controls(output,source,plan)
    return dict(source_sha256=source,controller_parent_source_sha256=PARENT_SOURCE,
        maximum_gpu_seconds=GPU_SECONDS,science_arms=4,science_gpu_hours=16,objective_evaluations=0)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True);parser.add_argument('--package',type=Path,required=True)
    parser.add_argument('--contexts',type=Path,required=True)
    args=parser.parse_args();print(json.dumps(prepare(args.output,args.package,args.contexts),indent=2))

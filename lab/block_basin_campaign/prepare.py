"""Freeze one independent PBS package, public contexts and two full stages."""
import argparse
import hashlib
import json
from pathlib import Path
from lab.final_round_campaign.package import encoded
from .contract import (CAMPAIGN,TARGET,FINISH,SCIENCE_FINISH,LATEST,LANE_SECONDS,
                       GPU_SECONDS,authority,validate_plan,read,save,digest)
from .controls import prepare_controls

ROOT=Path(__file__).resolve().parents[2]
DONOR=ROOT/'run_data/october3-20261003/retained-v3'


def build_plan(contexts,package_sha256):
    cases,qualification=contexts['cases'],contexts['qualification']
    assignments,sequence={},[]
    for index,base in enumerate([qualification,*cases]):
        name='PBS-Q' if index==0 else f'PBS-S{index}'
        qualified=index==0
        row={k:base[k] for k in ('case','topology_seed','optimizer_seed','base_hash')}
        row.update(arm=name,method='PBS',qualification=qualified,budget_seconds=14400,
            stop_seconds=600 if qualified else 14400,
            participant_runtime_cap_seconds=1440 if qualified else 16200,
            validation_runtime_cap_seconds=60 if qualified else 600,
            package_sha256=package_sha256)
        assignments[name]=row
        sequence.append(name)
    plan=dict(campaign=CAMPAIGN,target=TARGET,finish_by=FINISH,
        waves=dict(W1=dict(panel=cases,previous=None,finish_by=SCIENCE_FINISH,
            slots=dict(P0=dict(role='PBS',sequence=sequence,allocation_seconds=LANE_SECONDS,
                               latest_start=LATEST)))),
        resources=dict(max_concurrent_gpus=1,combined_max_concurrent_gpus=5,
            max_allocated_gpu_seconds=GPU_SECONDS,controller_seconds=39600,
            cpus_per_lane=4,memory_per_lane='32G'),
        packages=dict(PBS=package_sha256),assignments=assignments,
        authority=dict(authorized=True,human_quote='A distinct search method; 09:00; up to 15 GPU hours; from the ground up new method'),
        automatic_retries=0,automatic_replacements=0,uploads=False,remote_cleanup=False,
        analysis=contexts.get('analysis','Selected diagnostic contexts; no population mean or component causality.'))
    validate_plan(plan)
    return plan


def prepare(output,package,contexts):
    output,package,contexts=Path(output).resolve(),Path(package).resolve(strict=True),Path(contexts).resolve(strict=True)
    plan=build_plan(read(contexts),digest(package))
    output.mkdir(mode=0o700,parents=True,exist_ok=False)
    parent=read(DONOR/'source-manifest.json')
    members={}
    for name,expected in parent['files'].items():
        if name.startswith('repo/'):
            path=DONOR/name
            if digest(path)!=expected:
                raise ValueError('retained reusable source differs: '+name)
            members[name]=path.read_bytes()
    for folder in ('lab/block_basin_campaign','lab/campaigns','lab/final_round_campaign'):
        for path in (ROOT/folder).glob('*.py'):
            members['repo/'+path.relative_to(ROOT).as_posix()]=path.read_bytes()
    for path in (ROOT/'lab/block_basin_method').glob('*.py'):
        members['repo/'+path.relative_to(ROOT).as_posix()]=path.read_bytes()
    for name in ('block_basin_package','block_basin_validation'):
        path=ROOT/'lab'/(name+'.py')
        members['repo/lab/'+path.name]=path.read_bytes()
    members.update({'plan.json':encoded(plan),'context-receipt.json':contexts.read_bytes(),
        'preregistration.md':(ROOT/'docs/research/review-20261003/block-basin-overnight.md').read_bytes(),
        'runtime-policy.json':(DONOR/'runtime-policy.json').read_bytes(),
        'packages/PBS.zip':package.read_bytes()})
    for name,row in plan['assignments'].items():
        members['assignments/'+name+'.json']=encoded(row)
    files={name:hashlib.sha256(data).hexdigest() for name,data in sorted(members.items())}
    source=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    for name,data in members.items():
        path=output/name
        path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        path.write_bytes(data)
        path.chmod(0o600)
    save(output/'source-manifest.json',dict(source_sha256=source,files=files))
    save(output/'authorization.json',authority(source))
    prepare_controls(output,source,plan)
    return dict(source_sha256=source,maximum_gpu_hours=GPU_SECONDS/3600,
        science_arms=2,science_gpu_hours=8,objective_evaluations=0)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--package',type=Path,required=True)
    parser.add_argument('--contexts',type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(prepare(args.output,args.package,args.contexts),indent=2))

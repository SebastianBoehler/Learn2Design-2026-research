"""Freeze an independent GADE lane from the closed PBS execution support."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile
from lab.final_round_campaign.package import ROOT, encoded
from lab.gradient_de_package import TEMPLATE, HELPERS, retained_template
from .contract import (CAMPAIGN,TARGET,FINISH,SCIENCE_FINISH,LATEST,LANE_SECONDS,
    GPU_SECONDS,CONTROLLER_SECONDS,HUMAN_QUOTE,authority,validate_plan,read,save,digest)
from .controls import prepare_controls


def build_plan(contexts,package_sha256):
    cases,qualification = contexts['cases'],contexts['qualification']
    assignments,sequence = {},[]
    for index,base in enumerate([qualification,*cases]):
        name = 'GADE-Q' if index == 0 else f'GADE-S{index}'
        qualified = index == 0
        row = {key:base[key] for key in ('case','topology_seed','optimizer_seed','base_hash')}
        row.update(arm=name,method='GADE',qualification=qualified,budget_seconds=14400,
            stop_seconds=600 if qualified else 14400,
            participant_runtime_cap_seconds=1440 if qualified else 16200,
            validation_runtime_cap_seconds=60 if qualified else 600,
            package_sha256=package_sha256)
        assignments[name] = row
        sequence.append(name)
    plan = dict(campaign=CAMPAIGN,target=TARGET,finish_by=FINISH,
        waves=dict(W1=dict(panel=cases,previous=None,finish_by=SCIENCE_FINISH,
            slots=dict(P0=dict(role='GADE',sequence=sequence,allocation_seconds=LANE_SECONDS,
                               latest_start=LATEST)))),
        resources=dict(max_concurrent_gpus=1,combined_max_concurrent_gpus=5,
            max_allocated_gpu_seconds=GPU_SECONDS,controller_seconds=CONTROLLER_SECONDS,
            cpus_per_lane=4,memory_per_lane='32G'),
        packages=dict(GADE=package_sha256),assignments=assignments,
        authority=dict(authorized=True,human_quote=HUMAN_QUOTE),
        automatic_retries=0,automatic_replacements=0,uploads=False,remote_cleanup=False,
        analysis=contexts.get('analysis','Fixed-index outcome-exposed historical panel; '
            'matched N controls, no population ranking or component causality.'))
    validate_plan(plan)
    return plan


def check_historical_contexts(contexts):
    original = ROOT/'run_data/october3-20261003/retained-v3/plan.json'
    rows = read(original)['assignments'].values()
    for base in contexts['cases']:
        matches = [row for row in rows if row['method'] == 'N' and not row['qualification']
                   and all(row[key] == base[key] for key in
                           ('case','topology_seed','optimizer_seed','base_hash'))]
        if len(matches) != 1:
            raise ValueError('missing or ambiguous exact historical N context: '+base['case'])


def prepare(output,package,contexts):
    output = Path(output).resolve()
    package,contexts = Path(package).resolve(strict=True),Path(contexts).resolve(strict=True)
    plan = build_plan(read(contexts),digest(package))
    check_historical_contexts(read(contexts))
    parent = retained_template()
    members = {name:(TEMPLATE/name).read_bytes() for name in parent['files']
               if name.startswith('repo/')}
    folders = ('lab/gradient_de_campaign','lab/gradient_de_method')
    for folder in folders:
        for path in sorted((ROOT/folder).glob('*.py')):
            members['repo/'+path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for name in HELPERS:
        key = f'repo/lab/block_basin_method/{name}.py'
        if digest(ROOT/key.removeprefix('repo/')) != parent['files'][key]:
            raise ValueError('retained physical-resource helper differs')
    for name in ('gradient_de_package','gradient_de_validation'):
        path = ROOT/'lab'/(name+'.py')
        members['repo/lab/'+path.name] = path.read_bytes()
    with zipfile.ZipFile(package) as archive:
        identity = json.loads(archive.read('SCIENTIFIC_IDENTITY.json'))
        if identity['method'] != 'GADE':
            raise ValueError('package contains another method')
        members['repo/lab/__init__.py'] = archive.read('lab/__init__.py')
        for name,expected in identity['members'].items():
            if hashlib.sha256(archive.read(name)).hexdigest() != expected:
                raise ValueError('participant member hash differs: '+name)
            if name.startswith('lab/') and members.get('repo/'+name) != archive.read(name):
                raise ValueError('participant/replay execution source differs: '+name)
    members.update({'plan.json':encoded(plan),'context-receipt.json':contexts.read_bytes(),
        'preregistration.md':(ROOT/'docs/research/review-20261003/gradient-de-lane-20261005.md').read_bytes(),
        'runtime-policy.json':(TEMPLATE/'runtime-policy.json').read_bytes(),
        'packages/GADE.zip':package.read_bytes()})
    for name,row in plan['assignments'].items():
        members['assignments/'+name+'.json'] = encoded(row)
    files = {name:hashlib.sha256(data).hexdigest() for name,data in sorted(members.items())}
    source = hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    output.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,data in members.items():
        path = output/name
        path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        path.write_bytes(data)
        path.chmod(0o600)
    save(output/'source-manifest.json',dict(source_sha256=source,files=files))
    save(output/'authorization.json',authority(source))
    prepare_controls(output,source,plan)
    return dict(source_sha256=source,template_source_sha256=parent['source_sha256'],
        maximum_gpu_hours=GPU_SECONDS/3600,science_arms=9,science_gpu_hours=36,
        objective_evaluations=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--package',type=Path,required=True)
    parser.add_argument('--contexts',type=Path,required=True)
    args = parser.parse_args()
    print(json.dumps(prepare(args.output,args.package,args.contexts),indent=2))

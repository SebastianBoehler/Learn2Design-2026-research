"""Freeze exact anchors and sixteen outcome-blind, zero-evaluation contexts."""
import argparse
from datetime import datetime, timedelta
import hashlib
import json
from pathlib import Path
import random

from lab.experiment_context import prepare as context
from lab.final_round_campaign.package import encoded
from .contract import (CAMPAIGN,TARGET,WAVES,SLOTS,METHODS,ENDS,BEGINS,FINISH,
                       GPU_SECONDS,validate_plan,read,save,digest)
from .controls import prepare_controls

ROOT = Path(__file__).resolve().parents[2]
PREPARED = ROOT/'run_data/review-20261003/prepared'
DONOR = ROOT/'run_data/october2-20261002/device-relaunch-two'


def panel():
    original = read(PREPARED/'panel.json')
    panels = [original['cases']]
    rng = random.Random(202610030203)
    for wave in range(1,4):
        rows = []
        for index in range(4):
            topology, optimizer = rng.randrange(2**31), 303001+wave*100+index
            _, row = context(topology,optimizer,14400)
            row.update(case=f'{WAVES[wave]}L{index+1}',repeat_optimizer_seed=optimizer+100000,
                       entry_eval_count=0,cohort='unfiltered_fresh')
            rows.append(row)
        panels.append(rows)
    return panels


def build_plan(panels, packages, qualification):
    assignments, waves = {}, {}
    for index,wave in enumerate(WAVES):
        bases = panels[index]
        slots = {}
        for slot in SLOTS:
            role = (*METHODS,'R')[(SLOTS.index(slot)-index)%4]
            rows = []

            def arm(method,base,qualified=False,label=''):
                name = wave+'-'+slot+'-'+(label or base['case'])+'-'+method
                row = {k:base[k] for k in ('case','topology_seed','optimizer_seed','base_hash')}
                row.update(arm=name,method=method,qualification=qualified,budget_seconds=14400,
                    stop_seconds=600 if qualified else 14400,
                    participant_runtime_cap_seconds=1440 if qualified else 16200,
                    validation_runtime_cap_seconds=60 if qualified else 600,
                    package_sha256=packages[method])
                assignments[name] = row
                rows.append(name)

            for method in (('N','SG') if role=='R' else (role,)):
                arm(method,qualification,True,'qualification')
            if role=='R':
                for i,method in ((0,'N'),(0,'SG'),(1,'SG'),(1,'N')):
                    arm(method,dict(bases[i],optimizer_seed=bases[i]['repeat_optimizer_seed']))
            else:
                for base in bases:
                    arm(role,base)
            cap = 71100 if role=='R' else 69600
            slots[slot] = dict(role=role,sequence=rows,allocation_seconds=cap,
                latest_start=(datetime.fromisoformat(ENDS[index])-timedelta(seconds=cap)).isoformat())
        waves[wave] = dict(panel=bases,slots=slots,finish_by=ENDS[index],
            manager_begin=BEGINS[index],previous=WAVES[index-1] if index else None)
    plan = dict(campaign=CAMPAIGN,target=TARGET,finish_by=FINISH,waves=waves,
        resources=dict(max_concurrent_gpus=4,max_allocated_gpu_seconds=GPU_SECONDS,
                       controller_seconds=172800,cpus_per_lane=4,memory_per_lane='32G'),
        authority=dict(authorized=True,human_quote='Actually it approves. It’s let’s schedule rough out 7th since we anytime in between could interrruot orb reschedule'),
        packages=packages,assignments=assignments,automatic_retries=0,
        automatic_replacements=0,uploads=False,remote_cleanup=False,
        selection='W1 retained consecutive unfiltered draws; W2-W4 random seed202610030203; zero evaluations; no outcome filtering',
        analysis='Sixteen unique topologies; paired initial seeds N/SGR/NP. Repeats separate and averaged within topology before equal topology means. Method-slot rotation is descriptive, not randomized node control.',
        succession='Previous wave must validate all four complete lanes plus exact terminal accounting before any successor GPU admission.')
    validate_plan(plan)
    return plan


def prepare(output):
    output = Path(output).resolve()
    output.mkdir(mode=0o700,parents=True,exist_ok=False)
    packages = {m:digest(PREPARED/'packages'/(( 'SGR' if m=='SG' else m)+'.zip')) for m in METHODS}
    panels = panel()
    plan = build_plan(panels,packages,read(PREPARED/'panel.json')['qualification'])
    parent = read(DONOR/'source-manifest.json')
    members = {}
    for name,expected in parent['files'].items():
        if name.startswith('repo/'):
            path = DONOR/name
            if digest(path) != expected:
                raise ValueError('retained reusable source differs: '+name)
            members[name] = path.read_bytes()
    # Current shared lifecycle primitives are independently tested before launch.
    for path in (ROOT/'lab/campaigns').glob('*.py'):
        members['repo/'+path.relative_to(ROOT).as_posix()] = path.read_bytes()
    for path in Path(__file__).parent.glob('*.py'):
        if path.name != 'observe.py':
            members['repo/'+path.relative_to(ROOT).as_posix()] = path.read_bytes()
    members.update({'plan.json':encoded(plan),'context-receipt.json':encoded(panels),
                    'runtime-policy.json':(DONOR/'runtime-policy.json').read_bytes()})
    for method in METHODS:
        members['packages/'+method+'.zip'] = (PREPARED/'packages'/(
            ('SGR' if method=='SG' else method)+'.zip')).read_bytes()
    for name,row in plan['assignments'].items():
        members['assignments/'+name+'.json'] = encoded(row)
    files = {name:hashlib.sha256(data).hexdigest() for name,data in sorted(members.items())}
    source = hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    for name,data in members.items():
        path = output/name
        path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        path.write_bytes(data)
        path.chmod(0o600)
    save(output/'source-manifest.json',dict(source_sha256=source,files=files))
    save(output/'authorization.json',dict(campaign=CAMPAIGN,source_sha256=source,
        authorized=True,max_concurrent_gpus=4,max_allocated_gpu_seconds=GPU_SECONDS))
    prepare_controls(output,source,plan)
    return dict(source_sha256=source,maximum_gpu_hours=GPU_SECONDS/3600,
                science_arms=64,science_gpu_hours=256,objective_evaluations=0)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    print(json.dumps(prepare(parser.parse_args().output),indent=2))

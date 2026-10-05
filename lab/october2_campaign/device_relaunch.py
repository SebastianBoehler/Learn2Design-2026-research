"""Freeze the explicitly requested SGR/NP relaunch away from the failed node."""
import argparse
import json
from pathlib import Path

from lab.final_round_campaign.package import encoded
from .freeze import read_frozen, finish
from .specialize import change

ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT/'run_data/october2-20261002/binding-amendment-two'
REMOTE = '/mnt/lustre/work/gehler/gfh527/learn2design/october2d-20261002-two'
CAMPAIGN = 'OCTOBER2D-20261002'


def prepare(output):
    output = Path(output).resolve()
    output.mkdir(mode=0o700, parents=True, exist_ok=False)
    previous, members = read_frozen(PARENT)
    plan = json.loads(members['plan.json'])
    plan.update(campaign=CAMPAIGN,parent_source_sha256=previous['source_sha256'])
    plan['target']['remote_root'] = REMOTE
    plan['resources'].update(parent_terminal_GPU_seconds=34,aggregate_maximum_gpu_seconds=155974)
    plan['authority'].update(launch_requested=True,cap_approved=True,
        approval_required='user specifically requested the two lanes on October 2 at about11:26 Berlin')
    plan['amendment'] = dict(change='Exclude galvani-cn213 from GPU jobs; capture infrastructure visibility before CUDA',
        reason='Repeated pre-Objective CUDA no-device failure; same-node exclusion succeeded in September29 supplemental campaign',
        predecessor_source_sha256=previous['source_sha256'],unchanged_scientific_packages=True,
        user_request='so am I getting it right that we only have 1 lane active rn? then pls start the other 2 lanes as well pls')
    members['plan.json'] = encoded(plan)
    members['parent-binding-source-manifest.json'] = (PARENT/'source-manifest.json').read_bytes()
    members['parent-binding-terminal-observation.json'] = (ROOT/'run_data/october2-20261002/observations/replacement-initial.json').read_bytes()
    members['node-exclusion-precedent.md'] = (ROOT/'docs/research/2026-09-29-round3-galvani-launch.md').read_bytes()
    dep = members['repo/lab/october2_campaign/deployment.py'].decode()
    dep = change(dep,"CAMPAIGN = 'OCTOBER2R-20261002'",'CAMPAIGN = '+repr(CAMPAIGN))
    dep = change(dep,"REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/october2r-20261002-two')",'REMOTE = Path('+repr(REMOTE)+')')
    dep = change(dep,"    directives = '#SBATCH --no-requeue\\n'", "    directives = '#SBATCH --no-requeue\\n'\n    if kind!='manager':\n        directives += '#SBATCH --exclude=galvani-cn213\\n'")
    members['repo/lab/october2_campaign/deployment.py'] = dep.encode()
    infra = members['repo/lab/october2_campaign/infra.py'].decode()
    anchor = "    runtime = capture(policy)"
    early = """    save(root/'infra-smoke/visibility-before-import.json', dict(
        environment={name:os.environ.get(name) for name in (
            'CUDA_VISIBLE_DEVICES','CUDA_DEVICE_ORDER','SLURM_JOB_GPUS',
            'SLURM_STEP_GPUS','SLURM_GPU_BIND','SLURM_TRES_BIND','SLURM_STEP_GRES')},
        hostname=socket.gethostname(), cpu_affinity=sorted(os.sched_getaffinity(0)),
        cgroup=Path('/proc/self/cgroup').read_text(), objective_evaluations=0))
    if socket.gethostname().split('.')[0]=='galvani-cn213':
        raise ValueError('scheduler admitted the excluded failure node')
"""+anchor
    members['repo/lab/october2_campaign/infra.py'] = change(infra,anchor,early).encode()
    worker = members['repo/lab/october2_campaign/worker.py'].decode()
    worker = change(worker,'        cpu_affinity=sorted(os.sched_getaffinity(0)),',
        '        hostname=os.uname().nodename, cpu_affinity=sorted(os.sched_getaffinity(0)),')
    worker = change(worker,'    observed = algorithm = failure = None',
        "    if os.uname().nodename.split('.')[0]=='galvani-cn213':\n        raise ValueError('scheduler admitted the excluded failure node')\n    observed = algorithm = failure = None")
    members['repo/lab/october2_campaign/worker.py'] = worker.encode()
    source = finish(output, members)
    (output/'authorization.json').write_bytes(encoded(dict(campaign=CAMPAIGN,source_sha256=source,
        authorized=True,max_concurrent_gpus=2,max_allocated_gpu_seconds=104040,
        approved_cap_gpu_seconds=216000,aggregate_maximum_gpu_seconds=155974,
        human_quote=plan['amendment']['user_request'],scope='two exact SGR/NP lanes; original N continues')))
    return dict(source_sha256=source,remote_root=REMOTE,aggregate_maximum_gpu_seconds=155974,
                own_admission_latest='2026-10-02T11:35:00+02:00',authorized=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    print(json.dumps(prepare(parser.parse_args().output),indent=2))

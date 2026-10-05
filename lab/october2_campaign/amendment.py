"""Separate GPU-binding amendment; parent source/jobs remain immutable."""
import argparse
import importlib.util
import json
from pathlib import Path
import zipfile

from lab.final_round_campaign.package import digest,encoded
from .specialize import change

ROOT=Path(__file__).resolve().parents[2]
PARENT=ROOT/'run_data/october2-20261002/frozen-four-v4'
REMOTE='/mnt/lustre/work/gehler/gfh527/learn2design/october2r-20261002-two'
CAMPAIGN='OCTOBER2R-20261002'


def prepare(output):
    output=Path(output).resolve()
    output.mkdir(parents=True,mode=0o700,exist_ok=False)
    manifest=json.loads((PARENT/'source-manifest.json').read_text())
    members={name:(PARENT/name).read_bytes() for name in manifest['files']}
    if any(digest(data)!=manifest['files'][name] for name,data in members.items()):
        raise ValueError('approved parent source differs')
    plan=json.loads(members['plan.json'])
    plan.update(campaign=CAMPAIGN,parent_source_sha256=manifest['source_sha256'])
    plan['target']['remote_root']=REMOTE
    plan['lanes'].pop('N')
    plan['lanes'].pop('R2')
    remaining={arm for lane in plan['lanes'].values() for arm in lane['sequence']}
    plan['assignments']={a:r for a,r in plan['assignments'].items() if a in remaining}
    for name in list(members):
        if name.startswith('assignments/') and Path(name).stem not in remaining:
            members.pop(name)
    plan['resources'].update(max_concurrent_gpus=2,max_allocated_gpu_seconds=104040,
        lane_allocation_seconds={k:v['allocation_seconds'] for k,v in plan['lanes'].items()},
        proposed_cap_gpu_seconds=216000,parent_N_maximum_seconds=51900,
        parent_terminal_GPU_seconds=32,aggregate_maximum_gpu_seconds=155972)
    plan['authority'].update(launch_requested=False,cap_approved=True,
        approval_required='one explicit replacement amendment; no automatic retry')
    plan['amendment']=dict(change='GPU binding single:1 to none in all srun boundaries; early preimport visibility receipt',
        reason='Three terminal failures before Objective: CUDA_ERROR_NO_DEVICE; binding cause remains a hypothesis',
        original_failed_jobs=['2934119','2934120','2934121'],unchanged_scientific_packages=True)
    members['plan.json']=encoded(plan)
    members['parent-october2-source-manifest.json']=(PARENT/'source-manifest.json').read_bytes()
    diagnostic=(ROOT/'run_data/review-20261002/systems/cuda-failure-diagnosis.json').read_bytes()
    rows=json.loads(diagnostic)['failures']
    assert {v['job_id'] for v in rows.values()}=={'2934119','2934120','2934121'}
    assert [v['terminal']['elapsed'] for v in rows.values()]==['00:00:12','00:00:05','00:00:05']
    members['parent-failure-diagnosis.json']=diagnostic
    members['parent-observation.json']=(ROOT/'run_data/october2-20261002/observations/1033.json').read_bytes()
    dep=members['repo/lab/october2_campaign/deployment.py'].decode()
    dep=change(dep,"CAMPAIGN = 'OCTOBER2-20261002'",'CAMPAIGN = '+repr(CAMPAIGN))
    dep=change(dep,"LANES = ('N', 'SG', 'NP', 'R2')","LANES = ('SG', 'NP')")
    dep=change(dep,"REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/october2-20261002-four')",'REMOTE = Path('+repr(REMOTE)+')')
    dep=change(dep,'ALLOCATION_SECONDS = 3*LANE_SECONDS+(54900 if len(LANES)==4 else 0)+240','ALLOCATION_SECONDS = 104040')
    dep=dep.replace('--gpu-bind=single:1','--gpu-bind=none')
    members['repo/lab/october2_campaign/deployment.py']=dep.encode()
    driver=members['repo/lab/october2_campaign/driver.py'].decode()
    driver=change(driver,"LANES = ('N', 'SG', 'NP', 'R2')","LANES = ('SG', 'NP')")
    driver=driver.replace('--gpu-bind=single:1','--gpu-bind=none')
    members['repo/lab/october2_campaign/driver.py']=driver.encode()
    worker=members['repo/lab/october2_campaign/worker.py'].decode()
    anchor="    save(output / 'trace.json', {'trace':[]})"
    early=anchor+"""
    save(output / 'visibility-before-import.json', dict(
        environment={name:os.environ.get(name) for name in (
            'CUDA_VISIBLE_DEVICES','CUDA_DEVICE_ORDER','SLURM_JOB_GPUS',
            'SLURM_STEP_GPUS','SLURM_GPU_BIND','SLURM_TRES_BIND','SLURM_STEP_GRES')},
        cpu_affinity=sorted(os.sched_getaffinity(0)),
        cgroup=Path('/proc/self/cgroup').read_text(), objective_evaluations=0))"""
    members['repo/lab/october2_campaign/worker.py']=change(worker,anchor,early).encode()
    validator=members['repo/lab/october2_campaign/validation.py'].decode()
    validator=change(validator,"'result.json','runtime.json','scored-start.json','trace.json')",
                     "'result.json','runtime.json','scored-start.json','trace.json','visibility-before-import.json')")
    members['repo/lab/october2_campaign/validation.py']=validator.encode()
    files={n:digest(b) for n,b in sorted(members.items())}
    source=digest(json.dumps(files,sort_keys=True).encode())
    for name,data in members.items():
        path=output/name;path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        path.write_bytes(data);path.chmod(0o600)
    (output/'source-manifest.json').write_bytes(encoded(dict(files=files,source_sha256=source)))
    module=importlib.util.spec_from_file_location('binding_amendment',output/'repo/lab/october2_campaign/deployment.py')
    contract=importlib.util.module_from_spec(module);module.loader.exec_module(contract)
    contract.prepare_controls(output,source,plan)
    (output/'authorization.json').write_bytes(encoded(dict(campaign=CAMPAIGN,source_sha256=source,authorized=False,
        reason='explicit one-amendment approval required; original no-retry contract stays intact')))
    with zipfile.ZipFile(output/'source.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):archive.writestr(name,data)
        archive.writestr('source-manifest.json',(output/'source-manifest.json').read_bytes())
    receipt=dict(campaign=CAMPAIGN,source_sha256=source,packages=plan['packages'],
        replacement_maximum_gpu_seconds=104040,aggregate_maximum_gpu_seconds=155972,
        current_cap_gpu_seconds=216000,peak_gpus_including_parent_N=3,launch_authorized=False)
    (output/'proposal.json').write_bytes(encoded(receipt))
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    print(json.dumps(prepare(parser.parse_args().output),indent=2))

"""Freeze reviewable three/four-lane proposals without granting launch authority."""
import argparse
from datetime import datetime, timedelta
import importlib.util
import json
from pathlib import Path
import zipfile

from lab.final_round_campaign.package import ROOT, digest, encoded
from .packages import build as packages
from .specialize import PARENT, sources


def plan(contexts, hashes, lanes, remote):
    from .deployment import CAMPAIGN, IDENTITY, PYTHON, LANE_SECONDS
    assignments, sequences = {}, {}
    known = json.loads((PARENT/'plan.json').read_text())['assignments']['qualification-N']
    qualification = {k:known[k] for k in ('case','topology_seed','optimizer_seed','base_hash')}
    panel = [{k:r[k] for k in ('case','topology_seed','optimizer_seed','base_hash','n_params',
                               'source_power_count','cohort','entry_eval_count')}
             for r in contexts['cases']]

    def arm(name, method, base, qualify=False, repeat=False):
        row = {k:base[k] for k in ('case','topology_seed','optimizer_seed','base_hash')}
        row.update(arm=name,method=method,qualification=qualify,budget_seconds=14400,
                   stop_seconds=600 if qualify else 14400,
                   participant_runtime_cap_seconds=1440 if qualify else 16200,
                   validation_runtime_cap_seconds=60 if qualify else 600,
                   package_sha256=hashes[method])
        assignments[name] = row
        return name

    for method in ('N','SG','NP'):
        sequence = [arm('qualification-'+method,method,qualification,True)]
        sequence += [arm(base['case']+'-'+method,method,base) for base in panel]
        sequences[method] = dict(sequence=sequence,qualification_cap_seconds=1500,allocation_seconds=51900)
    if 'R2' in lanes:
        sequence = [arm('qualification-R2-'+m,m,qualification,True,True) for m in ('N','NP','SG')]
        base = dict(panel[0],optimizer_seed=401003)
        sequence += [arm('J2-'+m+'-r3',m,base) for m in ('N','NP','SG')]
        sequences['R2'] = dict(sequence=sequence,qualification_cap_seconds=4500,allocation_seconds=54900)
    finish = datetime.fromisoformat('2026-10-03T02:00:00+02:00')
    latest = finish-timedelta(seconds=51900)
    for row in sequences.values():
        row['allocation_latest_start'] = (finish-timedelta(seconds=row['allocation_seconds'])).isoformat()
    return dict(campaign=CAMPAIGN,state='frozen_reviewable_pending_new_cap_approval',
        authority=dict(launch_requested=True,cap_approved=False,uploads=False,
                       approval_required='new allocation cap and later hard finish; old cap closed'),
        target=dict(IDENTITY,ssh_alias='mlcloud-galvani',remote_root=remote,runtime_executable=PYTHON),
        resources=dict(max_concurrent_gpus=len(lanes),max_allocated_gpu_seconds=sum(r['allocation_seconds'] for r in sequences.values())+240,
            lane_allocation_seconds={k:r['allocation_seconds'] for k,r in sequences.items()},proposed_cap_gpu_seconds=(44 if len(lanes)==3 else 60)*3600,
            infrastructure_allocation_seconds=240,cpus_per_lane=4,memory_per_lane='32G',
            controller_cpus=1,controller_memory='4G',controller_allocation_seconds=61200),
        schedule=dict(allocation_latest_start=latest.isoformat(),
            cluster_validation_finish_by=finish.isoformat(),cluster_validation_finish_by_berlin=finish.isoformat(),
            desired_finish='2026-10-02T23:00:00+02:00',later_hard_finish_requires_approval=True),
        panel=panel,packages=hashes,assignments=assignments,lanes=sequences,
        automatic_retries=0,automatic_replacements=0,remote_cleanup=False,
        selection=contexts['selection'],analysis_groups=[
            'Selected J2 replication separate from K2/K3 fresh-topology mean.',
            'Initial optimizer seeds paired across N/SGR/NP.',
            'R2: separate J2 third-seed complete triplet; average paired seeds within J2 only.',
            'No geometry-insertion causal claim; probe bundle versus disabled fork differs in charged time/archive.'])


def prepare(output, count):
    output = Path(output).resolve()
    output.mkdir(mode=0o700,parents=True,exist_ok=False)
    lanes = ('N','SG','NP')+ (('R2',) if count==4 else ())
    remote = '/mnt/lustre/work/gehler/gfh527/learn2design/october2-20261002-'+('four' if count==4 else 'three')
    contexts_path = ROOT/'run_data/review-20261002/proposed-contexts.json'
    contexts = json.loads(contexts_path.read_text())
    hashes = packages(output/'packages')
    proposal = plan(contexts,hashes,lanes,remote)
    parent = json.loads((PARENT/'source-manifest.json').read_text())
    members = {}
    for name,expected in parent['files'].items():
        if name.startswith('repo/'):
            data = (PARENT/name).read_bytes()
            if digest(data) != expected:
                raise ValueError('retained parent source changed: '+name)
            members[name] = data
    members.update(sources(lanes,remote))
    members['plan.json'] = encoded(proposal)
    members['context-receipt.json'] = contexts_path.read_bytes()
    members['runtime-policy.json'] = (PARENT/'runtime-policy.json').read_bytes()
    members['parent-source-manifest.json'] = (PARENT/'source-manifest.json').read_bytes()
    for name,row in proposal['assignments'].items():
        members[f'assignments/{name}.json'] = encoded(row)
    for method in hashes:
        members[f'packages/{method}.zip'] = (output/f'packages/{method}.zip').read_bytes()
    files = {name:digest(data) for name,data in sorted(members.items())}
    source = digest(json.dumps(files,sort_keys=True).encode())
    for name,data in members.items():
        path = output/name
        path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        if path.exists() and path.read_bytes()!=data:
            raise ValueError('existing preparation bytes differ')
        path.write_bytes(data)
        path.chmod(0o600)
    manifest = dict(source_sha256=source,files=files)
    (output/'source-manifest.json').write_bytes(encoded(manifest))
    module_path = output/'repo/lab/october2_campaign/deployment.py'
    spec = importlib.util.spec_from_file_location('october2_frozen_deployment',module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    deployment = module.prepare_controls(output,source,proposal)
    (output/'authorization.json').write_bytes(encoded(dict(campaign=proposal['campaign'],
        source_sha256=source,authorized=False,reason='launch requested; exact cap/later ceiling await approval')))
    with zipfile.ZipFile(output/'source.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            archive.writestr(name,data)
        archive.writestr('source-manifest.json',encoded(manifest))
    receipt = dict(source_sha256=source,archive_sha256=digest((output/'source.zip').read_bytes()),
                   packages=hashes,lanes=list(lanes),allocated_gpu_seconds=deployment['allocated_gpu_seconds'],
                   approved=False,objective_evaluations=0)
    (output/'proposal.json').write_bytes(encoded(receipt))
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--lanes',type=int,choices=(3,4),required=True)
    args=parser.parse_args()
    print(json.dumps(prepare(args.output,args.lanes),indent=2))

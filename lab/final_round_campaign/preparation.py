"""Freeze authorized assignments, packages, runtime and the complete source closure."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import zipfile

from lab.round3_campaign.runtime import with_memory_request
from .deployment import (ALLOCATION_SECONDS, CAMPAIGN, IDENTITY, LANE_SECONDS,
                         PYTHON, REMOTE, prepare_controls, validate_plan)
from .package import ROOT, digest, encoded, prepare_packages

GROUNDWORK = ROOT / 'run_data/final-round-groundwork-20261001'
VERSIONS = {'dfbench':'0.3.3', 'jax':'0.9.0.1', 'jaxlib':'0.9.0.1',
    'jax-cuda13-plugin':'0.9.0.1', 'jax-cuda13-pjrt':'0.9.0.1',
    'differometor':'0.0.5', 'numpy':'2.4.6', 'h5py':'3.16.0',
    'optax':'0.2.8', 'scipy':'1.17.1'}
ENVIRONMENT = dict(JAX_ENABLE_X64='1', PYTHONHASHSEED='0',
    JAX_ENABLE_COMPILATION_CACHE='false', OMP_NUM_THREADS='4', OPENBLAS_NUM_THREADS='4')


def build_plan(packages):
    proposal = json.loads((GROUNDWORK / 'campaign-plan.json').read_text())
    assignments, lanes = {}, {}
    mechanics = dict(case='known-F2', topology_seed=1759889150, optimizer_seed=100100,
        base_hash='4cf823838d86c27cd19de26ae8eb0a7e586d87c9f06a9f19887e4533f76d06db')

    def assign(arm, method, base, *, qualification=False, repeat=False):
        row = {key:base[key] for key in ('case','topology_seed','optimizer_seed','base_hash')}
        qualified_stop = (120 if method == 'N' else 450) if repeat else 600
        qualified_cap = (500 if method == 'N' else 880) if repeat else 1440
        row.update(arm=arm, method=method, qualification=qualification, budget_seconds=14400,
            stop_seconds=qualified_stop if qualification else 14400,
            participant_runtime_cap_seconds=qualified_cap if qualification else 16200,
            validation_runtime_cap_seconds=60 if qualification else 600,
            package_sha256=packages[method]['zip_sha256'])
        assignments[arm] = row
        return arm

    for method in ('N', 'SG', 'B'):
        sequence = [assign('qualification-' + method, method, mechanics, qualification=True)]
        sequence += [assign(base['case'] + '-' + method, method, base) for base in proposal['panel']]
        lanes[method] = dict(sequence=sequence)
    sequence = [assign('qualification-R2-' + m, m, mechanics, qualification=True, repeat=True)
                for m in ('N','SG')]
    for case, method, seed in [('J1','N',201002),('J1','SG',201002),
                              ('J2','SG',201003),('J2','N',201003)]:
        base = next(p for p in proposal['panel'] if p['case'] == case)
        sequence.append(assign(case + '-' + method + '-r2', method, dict(base,optimizer_seed=seed)))
    lanes['R2'] = dict(sequence=sequence)
    plan = dict(schema='learn2design.final-round-execution.v1', campaign=CAMPAIGN,
        created_at=datetime.now(timezone.utc).isoformat(),
        state='authorized_frozen_pending_allocated_qualification',
        authority=dict(launch_authorized=True, resource_cap_approved=True,
            cloud_inspection_authorized=True, submission_upload_authorized=False,
            no_automatic_retries_or_replacements=True,
            user_approval='October 1: Four fresh bases plus repeats; 80 GPU-hour cap; '
                'pls start and schedule these 4 lanes so that they run and continue without needing ssh',
            fourth_lane_condition='Own four-hour sequence must be schedulable before admission cutoff.'),
        target=dict(IDENTITY, ssh_alias='mlcloud-galvani', remote_root=str(REMOTE),
                    runtime_executable=PYTHON),
        resources=dict(max_concurrent_gpus=4, approved_gpu_seconds=288000,
            max_allocated_gpu_seconds=ALLOCATION_SECONDS, lane_allocation_seconds=LANE_SECONDS,
            infrastructure_allocation_seconds=240, cpus_per_lane=4, memory_per_lane='32G',
            controller_cpus=1, controller_memory='4G', controller_allocation_seconds=86400),
        schedule=dict(allocation_latest_start='2026-10-01T11:55:00+00:00',
                      finish_by='2026-10-02T07:00:00+00:00',
                      cluster_validation_finish_by='2026-10-02T07:00:00+00:00'),
        panel=proposal['panel'], selection=proposal['selection'],
        packages={m:p['zip_sha256'] for m,p in packages.items()}, assignments=assignments, lanes=lanes,
        analysis_groups=proposal['analysis_groups'], score_contract=proposal['score_contract'],
        automatic_retries=0, automatic_replacements=0, remote_cleanup=False,
        qualification='Known F2, short explicit mechanism policy; evidence is lifecycle/API only.',
        science='Full 14400-second Objective clock for every planned cell; no horizon shortening.')
    validate_plan(plan)
    return plan


def source_paths():
    shared = ROOT / 'lab/campaigns'
    names = ('__init__.py','durable_artifacts.py','durable_json.py','remote_tasks.py',
        'remote_worker.py','resilient_remote_tasks.py','mlcloud_remote_tasks.py',
        'mlcloud_resilient_tasks.py','mlcloud_smoke_payload.py','mlcloud_smoke_plan.py',
        'mlcloud_smoke_run.py')
    files = [ROOT / 'lab' / n for n in ('__init__.py','experiment_context.py','experiment_scoring.py')]
    files += [shared / n for n in names] + sorted(shared.glob('slurm_*.py'))
    files += [ROOT/'lab/round3_campaign'/n for n in ('__init__.py','driver.py','runtime.py')]
    files += sorted(Path(__file__).parent.glob('*.py'))
    return files


def prepare(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('execution campaign output exists')
    output.mkdir(parents=True, mode=0o700)
    packages = prepare_packages(output / 'packages')
    plan = build_plan(packages)
    members = {'repo/' + p.relative_to(ROOT).as_posix():p.read_bytes() for p in source_paths()}
    members['plan.json'] = encoded(plan)
    contexts = GROUNDWORK / 'proposed-panel-contexts.json'
    if digest(contexts.read_bytes()) != json.loads((GROUNDWORK/'campaign-plan.json').read_text())['panel_contexts_sha256']:
        raise ValueError('predeclared zero-evaluation panel differs')
    members['context-receipt.json'] = contexts.read_bytes()
    for name in ('physics-lane-spec.json','optimization-lane-b-spec.json','evolution-readiness-spec.json'):
        members['preregistration/' + name] = (GROUNDWORK / name).read_bytes()
    for method in ('N','SG','B'):
        members['packages/' + method + '.zip'] = (output / 'packages' / (method + '.zip')).read_bytes()
    for arm,row in plan['assignments'].items():
        members['assignments/' + arm + '.json'] = encoded(row)
    policy = with_memory_request(dict(gpu_name='NVIDIA A100-PCIE-40GB', x64=True,
        cuda_major=13, packages=VERSIONS, cpu_limit=4, allowed_ram_percent=105,
        page_size_bytes=4096, execution_environment=ENVIRONMENT,
        slurm={k:IDENTITY[k] for k in ('cluster','account','partition','user')}),32*1024**3)
    members['runtime-policy.json'] = encoded(policy)
    hashes = {name:digest(data) for name,data in sorted(members.items())}
    source = digest(json.dumps(hashes,sort_keys=True).encode())
    for name,data in members.items():
        path = output / name
        if path.exists():
            if path.read_bytes() != data:
                raise ValueError('prepared existing package differs')
            continue
        path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        path.write_bytes(data)
        path.chmod(0o600)
    manifest = dict(source_sha256=source,files=hashes)
    (output/'source-manifest.json').write_bytes(encoded(manifest))
    authorization = dict(campaign=CAMPAIGN,source_sha256=source,authorized=True,
        methods=['N','SG','B'],max_concurrent_gpus=4,max_allocated_gpu_seconds=ALLOCATION_SECONDS,
        user_approval=plan['authority']['user_approval'],retries=0,replacements=0,
        remote_cleanup=False,uploads=False)
    (output/'authorization.json').write_bytes(encoded(authorization))
    deployment = prepare_controls(output,source,plan)
    with zipfile.ZipFile(output/'source.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(members):
            archive.writestr(name,members[name])
        archive.writestr('source-manifest.json',encoded(manifest))
    result = dict(campaign=CAMPAIGN,source_sha256=source,
        archive_sha256=digest((output/'source.zip').read_bytes()),
        package_sha256=plan['packages'],allocated_gpu_seconds=deployment['allocated_gpu_seconds'])
    (output/'proposal.json').write_bytes(encoded(result))
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    print(json.dumps(prepare(parser.parse_args().output),indent=2))

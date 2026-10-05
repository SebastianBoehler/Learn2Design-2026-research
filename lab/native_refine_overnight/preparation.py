"""Freeze the approved independent campaign locally, without cloud actions."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

from lab.round3_campaign.runtime import with_memory_request
from .package import prepare_packages

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / 'run_data/overnight-20260930/planning/plan.json'
VERSIONS = {'dfbench': '0.3.3', 'jax': '0.9.0.1', 'jaxlib': '0.9.0.1',
    'jax-cuda13-plugin': '0.9.0.1', 'jax-cuda13-pjrt': '0.9.0.1',
    'differometor': '0.0.5', 'numpy': '2.4.6', 'h5py': '3.16.0', 'optax': '0.2.8'}


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def assignments(plan, packages):
    rows = {}
    for method in ('N', 'NR'):
        for case in [dict(plan['mechanics'], case='mechanics'), *plan['cases']]:
            mechanics = case['case'] == 'mechanics'
            name = case['case'] + '-' + method
            rows[name] = dict(arm=name, method=method,
                case='known-F2' if mechanics else case['case'],
                topology_seed=case['topology_seed'], optimizer_seed=case['optimizer_seed'],
                base_hash=case['base_hash'], budget_seconds=14400,
                stop_seconds=600 if mechanics else 14400,
                participant_runtime_cap_seconds=1200 if mechanics else 16200,
                package_sha256=packages[method]['zip_sha256'])
    return rows


def source_paths():
    shared = ROOT / 'lab/campaigns'
    names = ('__init__.py', 'durable_artifacts.py', 'durable_json.py',
        'remote_tasks.py', 'remote_worker.py', 'resilient_remote_tasks.py',
        'mlcloud_remote_tasks.py', 'mlcloud_resilient_tasks.py',
        'mlcloud_smoke_payload.py', 'mlcloud_smoke_plan.py', 'mlcloud_smoke_run.py')
    files = [ROOT / 'lab/__init__.py', ROOT / 'lab/experiment_context.py',
             ROOT / 'lab/experiment_scoring.py']
    files += [shared / name for name in names] + sorted(shared.glob('slurm_*.py'))
    files += [ROOT / 'lab/round3_campaign' / name for name in ('__init__.py', 'driver.py', 'runtime.py')]
    files += sorted(Path(__file__).parent.glob('*.py'))
    required = {'driver.py', 'worker.py', 'validation.py', 'deployment.py',
                'dispatch.py', 'analysis.py', 'analysis_data.py'}
    if not required <= {p.name for p in Path(__file__).parent.glob('*.py')}:
        raise ValueError('independent campaign implementation incomplete')
    return files


def prepare(output):
    from .deployment import CAMPAIGN, prepare_controls, validate_plan
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('prepared campaign already exists')
    plan = json.loads(PLAN.read_text())
    validate_plan(plan)
    packages = prepare_packages(output / 'packages')
    plan['assignments'] = assignments(plan, packages)
    plan['comparison']['candidate_source_status'] = 'implemented and frozen exact NR package'
    plan['state'] = 'approved_source_frozen_pending_allocated_qualification'
    members = {'repo/' + p.relative_to(ROOT).as_posix(): p.read_bytes() for p in source_paths()}
    members['plan.json'] = encoded(plan)
    context = ROOT / plan['context_receipt']
    if digest(context.read_bytes()) != plan['context_receipt_sha256']:
        raise ValueError('public context receipt differs')
    members['context-receipt.json'] = context.read_bytes()
    for method in ('N', 'NR'):
        members[f'packages/{method}.zip'] = (output / f'packages/{method}.zip').read_bytes()
    for arm, row in plan['assignments'].items():
        members[f'assignments/{arm}.json'] = encoded(row)
    policy = with_memory_request(dict(gpu_name='NVIDIA A100-PCIE-40GB', x64=True,
        cuda_major=13, packages=VERSIONS, cpu_limit=4, allowed_ram_percent=105,
        page_size_bytes=4096, slurm={key: plan['target'][key]
            for key in ('cluster', 'account', 'partition', 'user')}), 32*1024**3)
    members['runtime-policy.json'] = encoded(policy)
    inputs = ROOT / 'run_data/overnight-20260930/analysis-plan'
    for name in ('cohort-manifest.json', 'planning-receipt.json', 'prospective-overlap.json'):
        members['analysis/' + name] = (inputs / name).read_bytes()
    hashes = {name: digest(data) for name, data in sorted(members.items())}
    identity = digest(json.dumps(hashes, sort_keys=True).encode())
    for name, data in members.items():
        path = output / name
        if path.exists():
            if path.read_bytes() != data:
                raise ValueError('prepared existing package differs')
            continue
        path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
        path.write_bytes(data)
        path.chmod(0o600)
    manifest = dict(source_sha256=identity, files=hashes)
    (output / 'source-manifest.json').write_bytes(encoded(manifest))
    authorization = dict(campaign=CAMPAIGN, source_sha256=identity, authorized=True,
        methods=['N', 'NR'], max_concurrent_gpus=2, max_allocated_gpu_seconds=104400,
        user_approval=plan['authority']['launch_approval'],
        retries=0, replacements=0, remote_cleanup=False, uploads=False)
    (output / 'authorization.json').write_bytes(encoded(authorization))
    deployment = prepare_controls(output, identity, plan)
    with zipfile.ZipFile(output / 'source.zip', 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(hashes):
            archive.writestr(name, members[name])
        archive.writestr('source-manifest.json', encoded(manifest))
    proposal = dict(campaign=CAMPAIGN, source_sha256=identity,
        archive_sha256=digest((output / 'source.zip').read_bytes()),
        package_sha256={method: row['zip_sha256'] for method, row in packages.items()},
        assignments=plan['assignments'], allocated_gpu_seconds=deployment['allocated_gpu_seconds'])
    (output / 'proposal.json').write_bytes(encoded(proposal))
    return proposal


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    print(json.dumps(prepare(parser.parse_args().output), indent=2))

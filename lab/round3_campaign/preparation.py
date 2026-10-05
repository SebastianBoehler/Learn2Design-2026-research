"""Freeze the approved Galvani source locally; never connect or submit to Slurm."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

from .runtime import with_memory_request


ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / 'docs/research/evidence/2026-09-29-round3-plan.json'
PACKAGES = ROOT / 'run_data/round3-preparation-20260929'
VERSIONS = {'dfbench': '0.3.3', 'jax': '0.9.0.1', 'jaxlib': '0.9.0.1',
            'jax-cuda13-plugin': '0.9.0.1', 'jax-cuda13-pjrt': '0.9.0.1',
            'differometor': '0.0.5', 'numpy': '2.4.6', 'h5py': '3.16.0',
            'optax': '0.2.8'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + '\n').encode()


def assignments(plan, package_hashes):
    rows = []
    for method in ('S', 'N', 'R'):
        mechanic = plan['mechanics']
        rows.append(dict(arm='mechanics-' + method, method=method,
            case=mechanic['case'], topology_seed=mechanic['topology_seed'],
            optimizer_seed=mechanic['optimizer_seed'], base_hash=mechanic['base_hash'],
            budget_seconds=mechanic['nominal_budget_seconds'],
            stop_seconds=mechanic['prefix_seconds'],
            participant_runtime_cap_seconds=mechanic['participant_runtime_cap_seconds'],
            package_sha256=package_hashes[method]))
    for arm in plan['arms']:
        rows.append(dict(arm, stop_seconds=arm['budget_seconds'],
                         package_sha256=package_hashes[arm['method']]))
    if (len(rows) != 9 or len({r['arm'] for r in rows}) != 9
            or sum(r['budget_seconds'] for r in rows if not r['arm'].startswith('mechanics')) != 86400):
        raise ValueError('expected three mechanics and exactly six four-hour science arms')
    return rows


def source_paths():
    shared = ROOT / 'lab/campaigns'
    files = [ROOT / 'lab/__init__.py', shared / '__init__.py',
             ROOT / 'lab/experiment_context.py', ROOT / 'lab/experiment_scoring.py',
             shared / 'durable_artifacts.py', shared / 'durable_json.py',
             shared / 'mlcloud_smoke_payload.py', shared / 'mlcloud_smoke_plan.py']
    files += [shared / name for name in ('remote_tasks.py', 'remote_worker.py',
        'resilient_remote_tasks.py', 'mlcloud_remote_tasks.py',
        'mlcloud_resilient_tasks.py', 'mlcloud_smoke_run.py')]
    files += sorted(shared.glob('slurm_*.py'))
    files += sorted(Path(__file__).parent.glob('*.py'))
    required = {'driver.py', 'worker.py', 'validation.py', 'runtime.py', 'deployment.py'}
    if not required.issubset({p.name for p in files}):
        raise ValueError('Round 3 runtime implementation is incomplete')
    return files


def prepare(output):
    output = Path(output)
    if output.exists():
        raise FileExistsError('prepared campaign already exists')
    plan = json.loads(PLAN.read_text())
    if (plan['campaign'] != 'ROUND3-A100-20260929'
            or plan['resources']['max_allocated_gpu_seconds'] != 105600
            or plan['authority'] != dict(cloud_preflight=True, cloud_launch=True, upload=False, remote_cleanup=False, cancel_released_jobs=False)):
        raise ValueError('expected the approved Galvani Round 3 scope')
    members = {'repo/' + p.relative_to(ROOT).as_posix(): p.read_bytes() for p in source_paths()}
    members['plan.json'] = encoded(plan)
    context_path = ROOT / plan['context_receipt']
    if digest(context_path.read_bytes()) != plan['context_receipt_sha256']:
        raise ValueError('context receipt differs from plan')
    members['context-receipt.json'] = context_path.read_bytes()
    package_hashes = {}
    for method in ('S', 'N', 'R'):
        archive = PACKAGES / f'draft-{method.lower()}.zip'
        manifest = json.loads((PACKAGES / f'manifest-{method.lower()}.json').read_text())
        data = archive.read_bytes()
        if digest(data) != manifest['sha256']:
            raise ValueError('draft package differs: ' + method)
        package_hashes[method] = digest(data)
        members[f'packages/{method}.zip'] = data
    for row in assignments(plan, package_hashes):
        members[f'assignments/{row["arm"]}.json'] = encoded(row)
    cgroup = plan['target']['cgroup_policy']
    runtime_policy = dict(gpu_name='NVIDIA A100-PCIE-40GB', x64=True, cuda_major=13,
        packages=VERSIONS, cpu_limit=4, allowed_ram_percent=cgroup['allowed_ram_percent'],
        page_size_bytes=cgroup['page_size_bytes'],
        slurm={key: plan['target'][key] for key in ('cluster', 'account', 'partition', 'user')})
    runtime_policy = with_memory_request(runtime_policy, 32 * 1024**3)
    members['runtime-policy.json'] = encoded(runtime_policy)
    hashes = {name: digest(data) for name, data in sorted(members.items())}
    identity = digest(json.dumps(hashes, sort_keys=True).encode())
    members['source-manifest.json'] = encoded(dict(source_sha256=identity, files=hashes))
    output.mkdir(parents=True, exist_ok=False, mode=0o700)
    for name, data in members.items():
        path = output / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    # This is a review template only. The driver requires authorization.json
    # separately bound to this source after explicit user campaign approval.
    authorization = dict(campaign=plan['campaign'], source_sha256=identity,
                         authorized=False, max_concurrent_gpus=3,
                         max_allocated_gpu_seconds=105600)
    (output / 'authorization-template.json').write_bytes(encoded(authorization))
    with zipfile.ZipFile(output / 'source.zip', 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(members.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 9, 29, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    proposal = dict(campaign=plan['campaign'], state='approved_galvani_prepared_pending_qualification',
        source_sha256=identity, archive_sha256=digest((output / 'source.zip').read_bytes()),
        source_members=len(hashes), assignments=9, package_sha256=package_hashes,
        preflight_verified=plan['target']['identity_verified'],
        cloud_connected=plan['target']['identity_verified'],
        capacity_booked=False, runtime_qualified=False,
        remaining=['source upload and exact readback',
                   'render and register exact Slurm scripts/identities',
                   'bounded infrastructure and mechanics qualification'])
    (output / 'proposal.json').write_bytes(encoded(proposal))
    return proposal


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    print(json.dumps(prepare(parser.parse_args().output), indent=2))

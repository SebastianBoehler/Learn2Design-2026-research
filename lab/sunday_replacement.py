"""Explicitly approved replacement lane; original attempts and science stay frozen."""
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.followup_wave.dependency import attach
from lab.followup_wave.deploy import bind_stage, preflight, spec_from, submit, validate_preparation
from lab.sunday_power.decision import verify_readiness
from lab.sunday_power.infrastructure import runtime_check, send_decision, upload
from lab.sunday_power.plan import validate_plan
from lab.sunday_power.protocol import ROOT, RUN, read_decision
from lab.sunday_power.retention import capture

LOCAL = RUN / 'replacement-plan'
REPLACES = {'arm-2': '2919810', 'arm-6': '2919811'}
GROUP = 'SUNDAY-POWER-001-REPLACEMENT-01'


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def gate(plan, authorization, original, preparation):
    if (authorization.get('approved') is not True or
            authorization.get('source') != plan['source'] or
            authorization.get('logical_indices') != [2, 6] or
            authorization.get('replaces') != REPLACES or
            authorization.get('plan_sha256') != digest(LOCAL / 'plan.json')):
        raise ValueError('replacement authorization differs')
    if (plan['replaces'] != REPLACES or plan['logical_indices'] != [2, 6] or
            any(original['jobs'][key] != job for key, job in REPLACES.items()) or
            plan['source'] != original['source'] or plan['source'] != preparation['source'] or
            plan['archive_sha256'] != preparation['archive_sha256'] or
            plan['local_root'] != str(LOCAL) or
            plan['remote_root'] != '/mnt/lustre/work/gehler/gfh527/learn2design/' + plan['name'] or
            not plan['name'].startswith('sunday-power-replacement-') or
            plan['maximum_concurrency'] != 1 or plan['maximum_campaign_concurrency'] != 4 or
            plan['exclude_node'] != 'galvani-cn205' or plan['full_scored_seconds_each'] != 14400 or
            plan['methods'] != ['A', 'A'] or plan['cases'] != [2, 0] or
            plan['no_automatic_retry'] is not True):
        raise ValueError('replacement scope differs')


def qualify(local, source):
    paths = [ROOT / 'lab/sunday_replacement.py', ROOT / 'lab/tests/test_sunday_replacement.py']
    manifest = {str(p.relative_to(ROOT)): digest(p) for p in paths}
    receipt_path = local / 'driver-qualification.json'
    if receipt_path.exists():
        receipt = read(receipt_path)
        if receipt['source'] != source or receipt['manifest'] != manifest or receipt['exit_code'] != 0:
            raise ValueError('replacement driver qualification drift')
        return receipt
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=', str(paths[1])],
        cwd=ROOT, capture_output=True, text=True,
        env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'))
    if result.returncode or any(digest(ROOT / name) != sha for name, sha in manifest.items()):
        raise ValueError('replacement driver qualification failed: ' + result.stdout + result.stderr)
    for path in paths:
        (local / path.name).write_bytes(path.read_bytes())
    receipt = dict(source=source, manifest=manifest, exit_code=0, stdout=result.stdout,
        stderr=result.stderr, at=datetime.now(timezone.utc).isoformat())
    frozen(receipt_path, receipt)
    return receipt


def reserve(row):
    with (ROOT / 'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT / 'lab/round2_usage.json'
        data = read(path)
        active = data.setdefault('active_allocations', [])
        same = [item for item in active if item.get('experiment') == GROUP]
        if any(item['source'] != row['source'] or item['remote_root'] != row['remote_root'] for item in same):
            raise ValueError('different replacement reservation exists')
        item = dict(experiment=GROUP, parent_experiment='SUNDAY-POWER-001',
            provider='MLCloud-Galvani', source=row['source'], remote_root=row['remote_root'],
            jobs=row['jobs'], replaces=REPLACES, science_arms=2, scored_seconds_per_arm=14400,
            maximum_new_concurrency=1, maximum_campaign_concurrency=4,
            no_automatic_retry=True, no_requeue=True, science_gpu_hours=8,
            maximum_allocation_gpu_hours=2 * (4 + 35 / 60))
        data['active_allocations'] = [r for r in active if r.get('experiment') != GROUP] + [item]
        save(path, data)


def dispatch(row):
    local, remote = Path(row['local_root']), Path(row['remote_root'])
    previous = None
    for key in ('arm-2', 'arm-6'):
        target = local / key / 'control'
        spec = spec_from(target)
        parents = (previous,) if previous is not None else ()
        if parents and not (target / 'prerequisite.json').exists():
            if (target.parent / 'remote-task.json').exists() or (target.parent / 'identity.json').exists():
                raise ValueError('submitted stage lacks its approved dependency')
            spec = attach(target, spec, parents)
        bind_stage(spec, row['name'] + '-' + key, remote / key)
        validate_plan(target, spec, row['source'], parents, 'arm')
        exclusions = [line for line in (target / 'job.sbatch').read_text().splitlines()
                      if line.startswith('#SBATCH --exclude=')]
        if exclusions != ['#SBATCH --exclude=galvani-cn205']:
            raise ValueError('replacement node exclusion differs')
        previous = submit(target.parent, remote, spec)
        if previous['job_id'] in REPLACES.values():
            raise ValueError('replacement reused an original job identity')
        if key in row['jobs'] and row['jobs'][key] != previous['job_id']:
            raise ValueError('registered replacement job differs')
        row['jobs'][key] = previous['job_id']
        save(local / 'deployment.json', row)
        reserve(row)
    if not (local / 'dispatched.json').exists():
        frozen(local / 'dispatched.json', row)
    return row


def main():
    plan, approval = read(LOCAL / 'plan.json'), read(LOCAL / 'authorization.json')
    original, prep = read(RUN / 'deployment.json'), read(RUN / 'preparation.json')
    gate(plan, approval, original, prep)
    prepared = Path(prep['local_root'])
    validate_preparation(prepared, prep)
    if read(prepared / 'tests.json')['exit_code'] != 0:
        raise ValueError('frozen scientific tests failed')
    decision = read_decision(prepared, plan['source'])
    verify_readiness(decision)
    if decision['choice'] != 'repeat':
        raise ValueError('replacement must retain eight-A decision')
    for key in REPLACES:
        receipt = capture(key)
        if receipt['job_id'] != REPLACES[key] or receipt['raw_files'] or receipt['accounting']['state'] not in ('FAILED', 'CANCELLED'):
            raise ValueError('original attempt was not retained unscored failure')
    for name in ('source.tar.gz', 'manifest.json', 'decision.json'):
        target = LOCAL / name
        if target.exists() and target.read_bytes() != (prepared / name).read_bytes():
            raise ValueError('replacement frozen bytes differ: ' + name)
        if not target.exists():
            target.write_bytes((prepared / name).read_bytes())
    qualification = qualify(LOCAL, plan['source'])
    launch_gate = dict(source=plan['source'], archive_sha256=plan['archive_sha256'],
        authorization_sha256=digest(LOCAL / 'authorization.json'),
        decision_sha256=digest(LOCAL / 'decision.json'), driver=qualification['manifest'],
        original_receipts={key: digest(RUN / f'retention-{key}.json') for key in REPLACES})
    if (LOCAL / 'launch-gate.json').exists():
        if read(LOCAL / 'launch-gate.json') != launch_gate:
            raise ValueError('replacement launch gate drift')
    else:
        frozen(LOCAL / 'launch-gate.json', launch_gate)
    if not (LOCAL / 'preflight.json').exists():
        preflight(LOCAL)
    runtime_check(LOCAL)
    expected = {key: plan[key] for key in ('name', 'source', 'local_root', 'remote_root', 'replaces')}
    expected['parent_remote_root'] = original['remote_root']
    if (LOCAL / 'deployment.json').exists():
        row = read(LOCAL / 'deployment.json')
        if any(row[key] != value for key, value in expected.items()) or not set(row['jobs']) <= set(REPLACES):
            raise ValueError('replacement registration differs')
    else:
        row = dict(expected, jobs={})
        frozen(LOCAL / 'deployment.json', row)
    reserve(row)
    remote = Path(row['remote_root'])
    upload(LOCAL, remote, row['source'])
    send_decision(LOCAL, remote)
    print(json.dumps(dispatch(row), indent=2))


if __name__ == '__main__':
    main()

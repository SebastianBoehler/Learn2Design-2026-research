"""Local receipt binding and explicitly authorized replacement attempt history."""
import hashlib
import json
from pathlib import Path

VALID = {'valid', 'scientifically_valid_failed_allocation'}


def read(path):
    return json.loads(Path(path).read_text())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def check_directory(directory, expected):
    directory = Path(directory)
    actual = {str(p.relative_to(directory)): digest(p) for p in directory.rglob('*') if p.is_file()}
    if actual != expected:
        raise ValueError('retained inventory/hash differs: '+str(directory))


def load_attempt(run, deployment, case, label):
    index, key = case['index'], f'arm-{case["index"]}'
    arm = dict(index=index, case_id=case['case_id'], method=case['method'], repeat=case['repeat'],
        attempt=label, validation_key=f'{label}:{index}', status='missing', detail='not registered', loss=None)
    job = deployment['jobs'].get(key)
    if job is None:
        return arm
    arm.update(job_id=job, status='pending', detail='registered; terminal retention not available locally')
    receipt_path = run/f'retention-{key}.json'
    if not receipt_path.exists():
        return arm
    receipt = read(receipt_path)
    accounting = receipt['accounting']
    if (receipt['source'] != deployment['source'] or receipt['job_id'] != job or receipt['key'] != key
            or accounting['job_id'] != job or accounting['cluster'] != 'galvani'
            or accounting['user'] != 'gfh527' or accounting['account'] != 'gehler'):
        raise ValueError('terminal receipt identity differs')
    arm.update(receipt_sha256=digest(receipt_path), allocation_state=accounting['state'],
        allocation_exit_code=accounting['exit_code'], detail=receipt['status'], status='failed')
    check_directory(receipt['stage_directory'], receipt['stage_files'])
    raw = receipt['raw_directory']
    if raw is None:
        return arm
    if not Path(raw).is_dir():
        return dict(arm, status='missing', detail='receipt exists but retained raw directory is missing')
    check_directory(raw, receipt['raw_files'])
    if receipt['status'] in ('validated', 'validated_raw_failed_allocation'):
        complete = accounting['state'] == 'COMPLETED' and accounting['exit_code'] == '0:0'
        arm.update(status='valid' if complete else 'scientifically_valid_failed_allocation', raw_directory=raw)
    return arm


def load_attempts(run, original, decision, archive_sha256):
    """An approved exact replacement registration supersedes its original endpoint."""
    groups = [[load_attempt(run, original, case, 'original')] for case in decision['assignments']]
    replacement = run/'replacement-plan'
    if not (replacement/'deployment.json').exists():
        return groups, None
    deployment = read(replacement/'deployment.json')
    authorization = read(replacement/'authorization.json')
    plan = read(replacement/'plan.json')
    expected = {f'arm-{i}': original['jobs'][f'arm-{i}'] for i in (2, 6)}
    if (authorization.get('approved') is not True or authorization.get('source') != original['source']
            or authorization.get('logical_indices') != [2, 6] or authorization.get('replaces') != expected
            or deployment['source'] != original['source'] or plan['source'] != original['source']
            or plan['archive_sha256'] != archive_sha256 or plan['replaces'] != expected
            or plan['logical_indices'] != [2, 6] or read(replacement/'decision.json') != decision
            or Path(deployment['local_root']).resolve() != replacement.resolve()
            or not set(deployment['jobs']) <= set(expected)):
        raise ValueError('replacement source, authorization or logical assignment differs')
    registered = list(deployment['jobs'].values())
    if (len(registered) != len(set(registered))
            or any(job in original['jobs'].values() for job in registered)):
        raise ValueError('replacement job identity is not fresh and unique')
    for group, case in zip(groups, decision['assignments'], strict=True):
        if f'arm-{case["index"]}' in deployment['jobs']:
            group.append(load_attempt(replacement, deployment, case, 'replacement'))
    return groups, dict(authorization_sha256=digest(replacement/'authorization.json'),
        deployment_sha256=digest(replacement/'deployment.json'), plan_sha256=digest(replacement/'plan.json'),
        replaces=expected, registered_jobs=deployment['jobs'])


def select_logical_attempts(groups):
    """Preserve all attempts; select by explicit registration order, never by loss."""
    rows = []
    for attempts in groups:
        if not attempts or attempts[0]['attempt'] != 'original' or len(attempts) > 2:
            raise ValueError('invalid logical attempt history')
        identity = tuple(attempts[0][key] for key in ('index', 'method', 'case_id', 'repeat'))
        if any(tuple(a[key] for key in ('index', 'method', 'case_id', 'repeat')) != identity for a in attempts):
            raise ValueError('replacement changed logical assignment')
        if len(attempts) == 2 and attempts[1]['attempt'] != 'replacement':
            raise ValueError('unregistered attempt ordering')
        rows.append(dict(attempts[-1], active_attempt=attempts[-1]['attempt'],
                         attempts=[dict(a) for a in attempts]))
    return rows

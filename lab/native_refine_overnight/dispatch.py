"""One-shot on-cluster dispatch; independently allocated overnight successors."""
import argparse
from datetime import datetime
import os
from pathlib import Path
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from lab.campaigns.mlcloud_smoke_run import build_remote_task, validate_outcome
from lab.campaigns.remote_tasks import RemoteTaskSpec
from lab.campaigns.remote_worker import submit_task
from lab.round3_campaign.runtime import check, with_memory_request
from lab.native_refine_overnight.deployment import (
    CAMPAIGN, METHODS, REMOTE, PYTHON, controls, digest, location, read, save)

PHASES = ('infra', 'mechanics', 'science', 'analysis', 'autonomous')


def local(root, path):
    return root / Path(path).relative_to(REMOTE)


def terminal(root, kind, spec):
    directory = root / location(kind)
    outcome = read(directory / 'outcome.json')
    validate_outcome(outcome, spec)
    job = outcome['job_id']
    if (read(directory / 'identity.json') != spec.identity(job)
            or read(directory / 'terminal.json') != dict(spec.identity(job),
                schema='learn2design.slurm-terminal.v1', state='COMPLETED', exit_code='0:0',
                elapsed=outcome['elapsed'], result_sha256=outcome['result_sha256'])
            or digest(local(root, spec.result_path)) != outcome['result_sha256']):
        raise ValueError('controller terminal binding differs: ' + kind)
    return outcome, read(local(root, spec.result_path))


def qualify_infrastructure(root, spec):
    outcome, result = terminal(root, 'infra', spec)
    directory = root / 'infra-smoke'
    metadata, runtime, policy = (read(path) for path in (
        directory/'runtime-metadata.json', directory/'runtime.json', root/'runtime-policy.json'))
    check(runtime, dict(with_memory_request(policy, 32*1024**3), cpu_limit=4))
    if (result.get('schema') != 'learn2design.mlcloud-smoke.v1'
            or result.get('status') != 'success' or result.get('job_id') != outcome['job_id']
            or result.get('task_id') != spec.task_id or result.get('experiment') != CAMPAIGN
            or runtime['job_id'] != outcome['job_id'] or runtime['gpu_uuid'] != result['gpu']['uuid']
            or len(result['cuda_visible_devices']) != 1
            or metadata.get('packages') != policy['packages']
            or metadata.get('runtime_policy_sha256') != digest(root / 'runtime-policy.json')
            or metadata.get('executable') != PYTHON or metadata.get('objective_evaluations') != 0):
        raise ValueError('allocated infrastructure runtime differs')
    return dict(status='validated', source_sha256=spec.source_sha256, job_id=outcome['job_id'],
        outcome_sha256=digest(directory/'outcome.json'), result_sha256=outcome['result_sha256'],
        files={name:digest(directory/name) for name in ('runtime.json','runtime-metadata.json',
            'result.json','identity.json','terminal.json','outcome.json')})


def qualify_mechanics(root, specs):
    rows = {}
    for method in METHODS:
        kind = 'mechanics-' + method
        outcome, result = terminal(root, kind, specs[kind])
        expected = dict(status='validated', source_sha256=specs[kind].source_sha256,
                        method=method, stage='mechanics', job_id=outcome['job_id'])
        if any(result.get(k) != v for k, v in expected.items()) or not result.get('files'):
            raise ValueError('mechanics validation differs: ' + method)
        driver = local(root, specs[kind].result_path).parent
        for name, expected_hash in result['files'].items():
            path = driver / name
            if (Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink()
                    or not path.resolve().is_relative_to(driver.resolve()) or digest(path) != expected_hash):
                raise ValueError('mechanics evidence differs: ' + method + '/' + name)
        rows[method] = dict(job_id=outcome['job_id'], result_sha256=outcome['result_sha256'],
                            outcome_sha256=digest(root/location(kind)/'outcome.json'))
    return dict(status='validated', source_sha256=specs['mechanics-N'].source_sha256, methods=rows)


def cutoff(plan):
    value = datetime.fromisoformat(plan['schedule']['science_latest_start'])
    if value.tzinfo is None:
        raise ValueError('science admission cutoff must include its timezone')
    return value.timestamp()


def wait_for(root, kinds, plan, wall, sleep):
    while not all((root / location(kind) / 'outcome.json').exists() for kind in kinds):
        for kind in kinds:
            path = root / location(kind) / 'outcome.json'
            if path.exists() and read(path).get('status') != 'success':
                raise RuntimeError('preflight controller failed: ' + kind)
        if wall() >= cutoff(plan):
            raise TimeoutError('preflight missed science admission cutoff')
        sleep(15)


def launch(root, phase, specs, source, *, submit, wall, plan, state=None):
    kinds = {'infra': ('infra',), 'analysis': ('analysis',),
             'mechanics': tuple('mechanics-'+m for m in METHODS),
             'science': tuple('science-'+m for m in METHODS)}[phase]
    if state is None:
        state = root / 'dispatch' / phase
        state.mkdir(parents=True, mode=0o700, exist_ok=False)
    failures = {}
    save(state/'started.json', dict(status='dispatching', source_sha256=source, tasks=list(kinds)))
    for kind in kinds:
        try:
            if phase != 'analysis' and wall() >= cutoff(plan):
                raise TimeoutError('new dispatch admission cutoff passed')
            task = build_remote_task(specs[kind], remote_python='/usr/bin/python3',
                                     remote_repo=REMOTE/'repo')
            save(state/f'{kind}-intent.json', task.as_dict())
            result = submit(root/'observer', task)
            if result.task_id != task.task_id or result.status not in ('starting', 'running'):
                raise RuntimeError('one-shot controller did not start: ' + result.status)
            save(state/f'{kind}-dispatched.json', dict(task_id=task.task_id, status=result.status,
                pid=result.pid, source_sha256=source))
        except Exception as error:
            failures[kind] = f'{type(error).__name__}: {error}'
            save(state/f'{kind}-failed.json', dict(status='failed', error=failures[kind],
                                                  source_sha256=source))
    if failures:
        save(state/'failed.json', dict(status='partial_dispatch_failure', failures=failures,
                                      source_sha256=source))
        raise RuntimeError('one-shot dispatch failures: ' + repr(failures))
    row = dict(status='controllers_dispatched', tasks=list(kinds), source_sha256=source)
    save(state/'complete.json', row)
    return row


def execute(root, *, phase='science', submit=submit_task, wall=time.time, sleep=time.sleep):
    os.umask(0o077)
    if phase not in PHASES:
        raise ValueError('unknown dispatch phase')
    root = Path(root).resolve(strict=True)
    manifest, plan, specs = controls(root)
    source = manifest['source_sha256']
    if phase == 'autonomous':
        state = root/'dispatch/autonomous'
        state.mkdir(parents=True, mode=0o700, exist_ok=False)
        save(state/'started.json', dict(status='preflight', source_sha256=source))
        try:
            analysis = 'dispatched'
            try:
                launch(root, 'analysis', specs, source, submit=submit, wall=wall, plan=plan)
            except RuntimeError as error:
                analysis = str(error)
            launch(root, 'infra', specs, source, submit=submit, wall=wall, plan=plan)
            wait_for(root, ('infra',), plan, wall, sleep)
            save(state/'infrastructure-validation.json', qualify_infrastructure(root, specs['infra']))
            launch(root, 'mechanics', specs, source, submit=submit, wall=wall, plan=plan)
            wait_for(root, tuple('mechanics-'+m for m in METHODS), plan, wall, sleep)
            save(state/'mechanics-validation.json', qualify_mechanics(root, specs))
            result = launch(root, 'science', specs, source, submit=submit, wall=wall, plan=plan)
            save(state/'complete.json', dict(result, analysis_dispatch=analysis))
            return result
        except BaseException as error:
            save(state/'failed.json', dict(status='failed', error=f'{type(error).__name__}: {error}',
                                          source_sha256=source))
            raise
    if phase not in ('mechanics', 'science'):
        return launch(root, phase, specs, source, submit=submit, wall=wall, plan=plan)
    state = root/'dispatch'/phase
    state.mkdir(parents=True, mode=0o700, exist_ok=False)
    save(state/'qualification-started.json', dict(status='checking_gates', source_sha256=source))
    try:
        save(state/'infrastructure-validation.json', qualify_infrastructure(root, specs['infra']))
        if phase == 'science':
            save(state/'mechanics-validation.json', qualify_mechanics(root, specs))
        return launch(root, phase, specs, source, submit=submit, wall=wall, plan=plan, state=state)
    except BaseException as error:
        if not (state/'failed.json').exists():
            save(state/'failed.json', dict(status='failed', error=f'{type(error).__name__}: {error}',
                                          source_sha256=source))
        raise


def remote_task(phase='science'):
    if phase not in PHASES:
        raise ValueError('unknown dispatch phase')
    return RemoteTaskSpec(task_id=REMOTE.name+'-dispatch-'+phase,
        command=('/usr/bin/python3', '-m', 'lab.native_refine_overnight.dispatch',
                 '--root', str(REMOTE), '--phase', phase), cwd=str(REMOTE),
        env={'PYTHONPATH': str(REMOTE/'repo')},
        result_path=str(REMOTE/'dispatch'/phase/'complete.json'), deadline_seconds=86400)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--phase', choices=PHASES, default='science')
    args = parser.parse_args()
    execute(args.root, phase=args.phase)

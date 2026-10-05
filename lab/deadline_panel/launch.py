"""Execution layer for the frozen proposal: exact-task launch, retention, barriers."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import fcntl
import hashlib
import json
from pathlib import Path
import shlex
import subprocess

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_remote_tasks import MlcloudRemoteTaskClient, SSH_OPTIONS
from lab.campaigns.mlcloud_resilient_tasks import run_resilient_task
from lab.campaigns.mlcloud_smoke_run import build_remote_task, validate_outcome
from lab.campaigns.runtime_provenance import canonical_fingerprint, EVALUATOR_PACKAGES
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.experiment_scoring import endpoint
from .start_guard import LATEST, validate as validate_start_guard
from .selection import select_challenger


SOURCE = 'ecf18801de6fdf56fea2e3689d7174c083f0851d97c0948b961ac81146b5688c'
STAGES = {'infra': ['infra-smoke'], 'mechanics-a': [f'mechanics-{i}' for i in range(3)],
          'mechanics-b': ['mechanics-3', 'mechanics-4'],
          **{f'wave-{wave}': [f'arm-{i}' for i in range(3 * (wave - 1), 3 * wave)]
             for wave in range(1, 6)}}


def read(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def hashes(directory):
    return {str(p.relative_to(directory)): digest(p) for p in sorted(directory.rglob('*')) if p.is_file()}


def checked_receipt(prepared, key):
    path = prepared / 'execution' / f'{key}.json'
    row = read(path)
    if row['source_sha256'] != SOURCE or row['status'] != 'validated':
        raise ValueError(f'{key} is not a validated completed allocation')
    if hashes(prepared / 'retained' / key) != row['files']:
        raise ValueError(f'{key} retained bytes changed')
    return row


def guard(prepared, stage, now=None):
    """Pure local barrier; an existing intent reconnects its exact tasks only."""
    proposal = read(prepared / 'proposal.json')
    if proposal['source_sha256'] != SOURCE or proposal['max_allocation_gpu_seconds'] != 252300:
        raise ValueError('proposal differs from the user-approved frozen campaign')
    authority = read(prepared / 'authorization.json')
    if any(authority.get(k) != v for k, v in dict(source_sha256=SOURCE,
            max_concurrent_gpus=3, max_allocation_gpu_seconds=252300, authorized=True).items()):
        raise ValueError('exact campaign authorization is missing')
    upload = read(prepared / 'uploaded.json')
    if upload.get('source_sha256') != SOURCE or upload.get('remote_root') != proposal['remote_root']:
        raise ValueError('exact source upload/preflight receipt is missing')
    names = list(STAGES)
    for earlier in names[:names.index(stage)]:
        for key in STAGES[earlier]:
            checked_receipt(prepared, key)
    intents = prepared / 'execution' / 'intents'
    current = intents / f'{stage}.json'
    for path in intents.glob('*.json'):
        if path.stem != stage:
            for key in read(path)['keys']:
                checked_receipt(prepared, key)
    if stage.startswith('wave-') and not current.exists() and (now or datetime.now(timezone.utc)) >= LATEST:
        raise ValueError('latest new science dispatch time has passed; retain existing jobs only')
    if stage == 'wave-5':
        selection = read(prepared / 'selection.json')
        records = {i: {name: read(prepared / 'retained' / f'arm-{i}' / 'run' / f'{name}.json')
                       for name in ('result', 'horizon')} for i in range(6, 12)}
        case = read(prepared / 'arm-14/assignment.json')
        if selection != select_challenger(read(prepared / 'plan.json'), records) or case['method'] != selection['selected_method']:
            raise ValueError('final W arm differs from the all-six durable selection')
    if stage.startswith('wave-'):
        mechanics_check(prepared)
        for key in STAGES[stage]:
            validate_start_guard(prepared, key)
    return proposal


def mechanics_check(prepared):
    rows = [read(prepared / 'retained' / f'mechanics-{i}' / 'run/mechanism.json') for i in range(5)]
    starts = [row['screen_audit']['selected_starts']['arrays']['candidates'] for row in rows]
    screens = [row['screen_audit']['screens'][0]['arrays']['candidates'] for row in rows]
    if any(item['shape'][0] != 1024 for item in screens) or any(item['shape'][0] != 16 for item in starts):
        raise ValueError('mechanics screening/selected-start population differs')
    if starts[0] != starts[1] or any(item != screens[0] for item in screens[1:]):
        raise ValueError('matched initial screens or S/N selected starts differ')
    details = [row['refinement'] for row in rows[2:]]
    for row in details:
        expected_steps = 24 if row['method'] == 'R' else 36
        if (row['evaluated_points'] != 1536 or row['steps'] != expected_steps
                or row['candidates'] != 64 or row['before'] != details[0]['before']):
            raise ValueError('refinement work/initial state differs')
        if row['method'] != 'R' and (len(set(row['selected'])) != 32 or row['rung']['age'] != 12):
            raise ValueError('adaptive refinement selection/moment age differs')


def spec_for(prepared, key):
    controls = validate_start_guard(prepared, key) if key.startswith('arm-') else prepared / key
    spec = SlurmJobSpec.from_dict(read(controls / 'spec.json'))
    if spec.source_sha256 != SOURCE or digest(controls / 'job.sbatch') != spec.script_sha256:
        raise ValueError('frozen allocation script or source differs')
    return spec


def client_for(prepared, proposal, key):
    remote = Path(proposal['remote_root'])
    return MlcloudRemoteTaskClient(ssh_alias='mlcloud-galvani', expected_cluster='galvani',
        expected_user='gfh527', remote_python='/usr/bin/python3', remote_root=str(remote / 'repo'),
        task_root=str(remote / 'observer'), local_result=prepared / 'execution' / f'{key}-outcome.json')


def fetch(prepared, proposal, key, client):
    if client.resource_status().value != 'running':
        raise ValueError('cluster/user identity differs before retention')
    target = prepared / 'retained' / key
    if target.exists():
        return target
    partial = target.with_name(key + '.partial')
    partial.mkdir(parents=True, exist_ok=True, mode=0o700)
    subprocess.run(['rsync', '-rtz', '--timeout=60', '-e', shlex.join(('ssh', *SSH_OPTIONS)),
                    'mlcloud-galvani:' + proposal['remote_root'] + '/' + key + '/',
                    str(partial) + '/'], check=True, timeout=900)
    if not (partial / 'terminal.json').exists() or not (partial / 'outcome.json').exists():
        raise RuntimeError('exact controller has no durable terminal outcome; partial retained, never resubmit')
    terminal, outcome = read(partial / 'terminal.json'), read(partial / 'outcome.json')
    if terminal.get('state') == 'COMPLETED' and outcome.get('status') != 'success':
        raise RuntimeError('controller outcome uncertain; partial retained; explicit exact-job recovery required')
    partial.rename(target)
    return target


def validate_retained(prepared, key, directory):
    spec = spec_for(prepared, key)
    identity, terminal, outcome = (read(directory / f'{name}.json')
                                   for name in ('identity', 'terminal', 'outcome'))
    job = identity['job_id']
    if identity != spec.identity(job):
        raise ValueError('retained allocation identity differs')
    validate_outcome(outcome, spec)
    if outcome['job_id'] != job or terminal != dict(spec.identity(job),
            schema='learn2design.slurm-terminal.v1', state='COMPLETED', exit_code='0:0',
            elapsed=outcome['elapsed'], result_sha256=outcome['result_sha256']):
        raise ValueError('exact successful terminal accounting differs')
    result_path = directory / spec.result_path.name
    if digest(result_path) != outcome['result_sha256']:
        raise ValueError('controller result fingerprint differs')
    if key == 'infra-smoke':
        result = read(result_path)
        if (result['status'] != 'success' or result['job_id'] != job
                or result['task_id'] != spec.task_id or result['gpu']['name'] != 'NVIDIA A100-PCIE-40GB'):
            raise ValueError('infrastructure smoke differs')
        return dict(job_id=job, elapsed=outcome['elapsed'], kind='infrastructure')
    process = read(result_path)
    if (process.get('source_sha256') != SOURCE or process.get('job_id') != job
            or process.get('status') != 'success' or process.get('exit_code') != 0 or process.get('timed_out')):
        raise ValueError('scientific process failed; retained endpoint is not erased')
    for name, expected in process['files'].items():
        path = directory / name
        if not path.resolve().is_relative_to(directory.resolve()) or digest(path) != expected:
            raise ValueError('raw scientific bytes differ')
    required = {'run/' + name for name in ('result.json', 'horizon.json', 'trace.json', 'source.zip', 'policy-execution.json')}
    if not required <= process['files'].keys():
        raise ValueError('required scientific evidence missing')
    case = read(prepared / key / 'assignment.json')
    context = next(row for row in read(prepared / 'plan.json')['contexts'] if row['case'] == case['case'])
    result, horizon = read(directory / 'run/result.json'), read(directory / 'run/horizon.json')
    if (read(directory / 'assignment.json') != case or result['parameters']['method'] != case['method']
            or any(result['identity'][k] != case[k] for k in ('topology_seed', 'optimizer_seed'))
            or result['identity']['base_hash'] != context['base_hash']):
        raise ValueError('method/case/seed differs')
    stop = case['stop_seconds']
    if (result['execution']['status'] != 'returned' or result['evidence']['status'] != 'recorded'
            or result['policy_execution']['status'] != 'as_declared'
            or read(directory / 'run/policy-execution.json') != result['policy_execution']
            or result['parameters']['stop_seconds'] != stop or result['budget_seconds'] != 14400
            or horizon['kind'] != ('full' if stop == 14400 else 'mechanics_prefix')
            or horizon['nominal_seconds'] != 14400 or horizon['requested_stop_seconds'] != stop
            or horizon['actual_scored_seconds'] != result['scored_seconds'] or result['scored_seconds'] < stop):
        raise ValueError('planned policy/horizon did not complete')
    trace = read(directory / 'run/trace.json')['trace']
    if (endpoint(trace, budget_seconds=14400) != result['endpoint']
            or endpoint(trace, budget_seconds=stop) != horizon['endpoint']
            or digest(directory / 'run/source.zip') != result['source']['sha256']):
        raise ValueError('endpoint/source does not reproduce from raw')
    runtime = read(directory / 'runtime.json')
    if canonical_fingerprint({k: v for k, v in runtime.items() if k != 'runtime_fingerprint'}) != runtime['runtime_fingerprint']:
        raise ValueError('runtime provenance fingerprint differs')
    evaluator = {'packages': {k: runtime['packages'][k] for k in EVALUATOR_PACKAGES},
                 'sources': {k: runtime['evaluator_sources'][k] for k in EVALUATOR_PACKAGES}}
    if canonical_fingerprint(evaluator) != runtime['evaluator_fingerprint']:
        raise ValueError('evaluator provenance fingerprint differs')
    if (runtime['jax']['default_backend'] != 'gpu' or not runtime['jax']['enable_x64']
            or [d['device_kind'] for d in runtime['jax']['devices']] != ['NVIDIA A100-PCIE-40GB']
            or runtime['cuda']['major'] != 13):
        raise ValueError('planned A100/CUDA/x64 runtime differs')
    if key.startswith('mechanics-') and case['method'] in ('C', 'R', 'U'):
        mechanism = read(directory / 'run/mechanism.json')
        if mechanism.get('refinement', {}).get('evaluated_points') != 1536:
            raise ValueError('declared initialization refinement not demonstrated')
    return dict(job_id=job, elapsed=outcome['elapsed'], kind='science',
                endpoint=horizon['endpoint'], evaluator_fingerprint=runtime['evaluator_fingerprint'])


def run_one(prepared, proposal, key, now=None):
    receipt_path = prepared / 'execution' / f'{key}.json'
    if receipt_path.exists():
        return checked_receipt(prepared, key)
    spec = spec_for(prepared, key)
    client = client_for(prepared, proposal, key)
    task = build_remote_task(spec, remote_python='/usr/bin/python3', remote_repo=Path(proposal['remote_root']) / 'repo')
    task_path = prepared / 'execution' / f'{key}-task.json'
    if key.startswith('arm-') and (now or datetime.now(timezone.utc)) >= LATEST:
        if not task_path.exists() or client.resource_status().value != 'running':
            raise ValueError('after cutoff only exact existing remote tasks may reconnect')
        if client.inspect(task.task_id).task_id != task.task_id:
            raise ValueError('existing remote task identity differs')
    if task_path.exists():
        if read(task_path) != task.as_dict():
            raise ValueError('existing exact task differs; never resubmit')
    else:
        frozen(task_path, task.as_dict())
    error = None
    try:
        run_resilient_task(client, task, validate=lambda row: validate_outcome(row, spec),
                           poll_seconds=30, recovery_seconds=300)
    except Exception as caught:
        error = caught
    directory = fetch(prepared, proposal, key, client)
    try:
        detail = validate_retained(prepared, key, directory)
        row = dict(status='validated', key=key, source_sha256=SOURCE, files=hashes(directory), **detail)
    except Exception as caught:
        row = dict(status='failed_retained', key=key, source_sha256=SOURCE,
                   files=hashes(directory), error=str(caught), observer_error=str(error) if error else None)
    frozen(receipt_path, row)
    if row['status'] != 'validated':
        raise RuntimeError(f'{key} retained but not validated: {row["error"]}') from error
    return row


def run_stage(prepared, stage):
    execution = prepared / 'execution'
    execution.mkdir(exist_ok=True, mode=0o700)
    with (execution / 'launch.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        proposal = guard(prepared, stage)
        intent = execution / 'intents' / f'{stage}.json'
        if not intent.exists():
            frozen(intent, dict(stage=stage, keys=STAGES[stage], source_sha256=SOURCE,
                                created_at=datetime.now(timezone.utc).isoformat()))
        with ThreadPoolExecutor(max_workers=3) as pool:
            return list(pool.map(lambda key: run_one(prepared, proposal, key), STAGES[stage]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', type=Path, required=True)
    parser.add_argument('--stage', choices=tuple(STAGES), required=True)
    args = parser.parse_args()
    print(json.dumps(run_stage(args.prepared.resolve(), args.stage), indent=2))

"""Read-only progress for exact allocations already named by local stage intents."""
import argparse
from datetime import datetime, timezone
import fcntl
import json
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from .launch import SOURCE, STAGES, client_for, read, spec_for


READ = '''import json,sys
from pathlib import Path
request=json.loads(sys.argv[1])
rows={}
for key, files in request.items():
    row={}
    for name, filename in files.items():
        path=Path(filename)
        value=json.loads(path.read_text()) if path.is_file() else None
        if name=='partial' and value is not None:
            trace=value.pop('trace')
            value['trace_rows']=len(trace)
            value['last_sample_seconds']=trace[-1]['seconds'] if trace else None
        row[name]=value
    rows[key]=row
print(json.dumps(rows,allow_nan=False))
'''
QUERY = '''import json,subprocess,sys
rows={}
for name,command in json.loads(sys.argv[1]).items():
    result=subprocess.run(command,capture_output=True,text=True,timeout=30)
    rows[name]={'returncode':result.returncode,'stdout':result.stdout,'stderr':result.stderr}
print(json.dumps(rows))
'''
FIELDS = {
    'queue': ('job_id', 'user', 'account', 'job_name', 'state', 'elapsed', 'limit', 'start', 'reason'),
    'accounting': ('job_id', 'user', 'account', 'job_name', 'state', 'elapsed', 'exit_code',
                   'start', 'end', 'allocated_resources'),
}


def launch_lock_held(prepared):
    path = prepared / 'execution/launch.lock'
    if not path.exists():
        return False
    with path.open() as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        fcntl.flock(stream, fcntl.LOCK_UN)
    return False


def scope(prepared):
    proposal = read(prepared / 'proposal.json')
    if proposal['source_sha256'] != SOURCE:
        raise ValueError('snapshot proposal source differs')
    root = Path(proposal['remote_root'])
    if root != Path('/mnt/lustre/work/gehler/gfh527/learn2design/deadline-panel-20260928-1000'):
        raise ValueError('snapshot remote campaign root differs')
    specs = {}
    for path in sorted((prepared / 'execution/intents').glob('*.json')):
        intent = read(path)
        if (path.stem not in STAGES or intent.get('stage') != path.stem
                or intent.get('source_sha256') != SOURCE or intent.get('keys') != STAGES[path.stem]):
            raise ValueError('snapshot stage intent differs')
        for key in intent['keys']:
            spec = spec_for(prepared, key)
            if (spec.campaign_dir != root / key or spec.cluster != 'galvani'
                    or spec.user != 'gfh527' or spec.account != 'gehler'):
                raise ValueError('snapshot allocation is outside the exact campaign')
            specs[key] = spec
    return proposal, specs


def remote(client, program, payload):
    if client.resource_status().value != 'running':
        raise ValueError('snapshot remote cluster/user differs')
    command = shlex.join(['/usr/bin/python3', '-c', program, json.dumps(payload)])
    return json.loads(client._ssh(command, timeout=90))


def register(prepared, key, spec, identity):
    job = identity.get('job_id')
    if not isinstance(job, str) or not job.isascii() or not job.isdigit() or identity != spec.identity(job):
        raise ValueError('snapshot exact job identity differs')
    path = prepared / 'execution/registrations' / f'{key}.json'
    try:
        frozen(path, identity)
    except FileExistsError:
        if read(path) != identity:
            raise ValueError('registered allocation job ID changed') from None
    return job


def scheduler(client, identities):
    if not identities:
        return {}
    ids = ','.join(sorted(identities, key=int))
    commands = {
        'queue': ['squeue', '--noheader', '--jobs', ids, '--format=%i|%u|%a|%128j|%T|%M|%l|%S|%R'],
        'accounting': ['sacct', '--noheader', '--parsable2', '--allocations', '--jobs', ids,
                       '--starttime=2026-09-28',
                       '--format=JobIDRaw,User,Account,JobName%128,State,Elapsed,ExitCode,Start,End,AllocTRES'],
    }
    results = remote(client, QUERY, commands)
    for name, result in results.items():
        result['rows'] = []
        for line in result.pop('stdout').splitlines():
            values = [value.strip() for value in line.strip().split('|')]
            if len(values) != len(FIELDS[name]) or values[0] not in identities:
                raise ValueError('scheduler returned a row outside registered exact IDs')
            row = dict(zip(FIELDS[name], values, strict=True))
            identity = identities[row['job_id']]
            if any(row[k] != identity[k] for k in ('user', 'account', 'job_name')):
                raise ValueError('scheduler row identity differs from registration')
            result['rows'].append(row)
    return results


def snapshot(prepared):
    now = datetime.now(timezone.utc)
    result = dict(at=now.isoformat(), source_sha256=SOURCE, status='observed',
                  launch_lock_held=launch_lock_held(prepared), allocations={}, scheduler={})
    output = prepared / 'monitoring' / (now.strftime('%Y%m%dT%H%M%S.%fZ') + '.json')
    try:
        proposal, specs = scope(prepared)
        if specs:
            client = client_for(prepared, proposal, next(iter(specs)))
            requests = {}
            for key, spec in specs.items():
                root = spec.campaign_dir
                requests[key] = {name: str(root / path) for name, path in dict(
                    identity='identity.json', terminal='terminal.json', outcome='outcome.json',
                    process='process.json', horizon='run/horizon.json',
                    scored_start='run/scored-start.json', partial='run/partial-trace.json').items()}
                requests[key]['task'] = str(root.parent / 'observer' / spec.task_id / 'state.json')
            result['allocations'] = remote(client, READ, requests)
            identities = {}
            for key, row in result['allocations'].items():
                spec = specs[key]
                if row['task'] is not None and row['task'].get('task_id') != spec.task_id:
                    raise ValueError('observer task identity differs')
                if row['identity'] is not None:
                    job = register(prepared, key, spec, row['identity'])
                    if job in identities:
                        raise ValueError('two allocation keys share a job ID')
                    identities[job] = row['identity']
                elif (prepared / 'execution/registrations' / f'{key}.json').exists():
                    raise ValueError('previously registered remote allocation identity disappeared')
                receipt = prepared / 'execution' / f'{key}.json'
                row['local_receipt_status'] = read(receipt)['status'] if receipt.exists() else None
                row['pending_check'] = ('none' if row['local_receipt_status'] == 'validated' else
                    'retain_and_validate' if row['terminal'] is not None else
                    'await_job_identity' if row['identity'] is None else
                    'await_scored_start' if row['scored_start'] is None else 'await_terminal')
            result['scheduler'] = scheduler(client, identities)
            if any(row['returncode'] for row in result['scheduler'].values()):
                result['status'] = 'scheduler_error'
    except Exception as error:
        result.update(status='failed', error=f'{type(error).__name__}: {error}')
    frozen(output, result)
    return dict(receipt=str(output), **result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared', required=True, type=Path)
    row = snapshot(parser.parse_args().prepared.resolve())
    print(json.dumps(row, indent=2))
    raise SystemExit(0 if row['status'] == 'observed' else 1)

"""Retrieve and validate one terminal arm from the exact overnight deployment."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
import subprocess

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.reset_age.transport import ssh
from .protocol import RUN, assignment
from .validate import validated


def registered(index, pilot):
    case = assignment(index, pilot=pilot)
    deployment = json.loads((RUN / 'deployment.json').read_text())
    remote = Path(deployment['remote_root'])
    if (remote.parent != Path('/mnt/lustre/work/gehler/gfh527/learn2design') or
            remote.name != deployment['name'] or
            not remote.name.startswith('overnight-wave-') or
            deployment['source'] != json.loads((RUN / 'preparation.json').read_text())['source']):
        raise ValueError('overnight deployment identity differs')
    key = ('pilot' if pilot else 'arm') + f'-{index}'
    job = deployment['jobs'][key]
    if not isinstance(job, str) or not job.isdigit():
        raise ValueError('unregistered Slurm job')
    return case, deployment, remote, key, job


def terminal(job):
    output = ssh(shlex.join(['sacct', '-X', '-n', '-P', '-j', job,
        '--format=JobIDRaw,User,Account,Cluster,State,ExitCode']))
    rows = [line.split('|') for line in output.decode().splitlines() if line.strip()]
    match = [row for row in rows if len(row) == 6 and row[0] == job]
    if len(match) != 1 or match[0][1:] != ['gfh527', 'gehler', 'galvani', 'COMPLETED', '0:0']:
        raise ValueError(f'arm {job} has no successful terminal accounting: {rows}')


def capture(index, pilot=False):
    case, deployment, remote, key, job = registered(index, pilot)
    terminal(job)
    ident = json.loads(ssh('cat ' + shlex.quote(str(remote / key / 'identity.json'))))
    if any(ident.get(name) != value for name, value in dict(
            job_id=job, source_sha256=deployment['source'], cluster='galvani',
            user='gfh527', account='gehler').items()):
        raise ValueError('remote allocation identity differs')
    kind = 'pilots' if pilot else 'arms'
    target = RUN / 'retained-20260924' / kind / str(index)
    if not target.exists():
        partial = target.parent / (str(index) + '.partial')
        partial.mkdir(parents=True, exist_ok=True, mode=0o700)
        command = ['rsync', '-rtz', '--timeout=60', '-e',
            'ssh -o BatchMode=yes -o ConnectTimeout=15',
            'mlcloud-galvani:' + str(remote / kind / str(index)) + '/',
            str(partial) + '/']
        subprocess.run(command, check=True, timeout=900)
        validated(partial, deployment['source'], index, pilot=pilot)
        partial.rename(target)
    validated(target, deployment['source'], index, pilot=pilot)
    files = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
             for p in sorted(target.iterdir()) if p.is_file()}
    frozen(RUN / f'retention-{key}.json', dict(case=case, job_id=job,
        source=deployment['source'], files=files, directory=str(target),
        captured_at=datetime.now(timezone.utc).isoformat()))
    return target


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('index', type=int)
    parser.add_argument('--pilot', action='store_true')
    print(capture(**vars(parser.parse_args())))

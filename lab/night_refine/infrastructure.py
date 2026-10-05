"""Exact source upload, runtime metadata and allocation registration."""
import fcntl
import hashlib
import json
from pathlib import Path
import shlex

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.followup_wave.transport import ssh, send
from .protocol import ROOT, EXPERIMENT


def reserve(row):
    with (ROOT / 'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT / 'lab/round2_usage.json'
        data = json.loads(path.read_text())
        active = data.setdefault('active_allocations', [])
        same = [item for item in active if item.get('experiment') == EXPERIMENT]
        if any(item['source'] != row['source'] or item['remote_root'] != row['remote_root'] for item in same):
            raise ValueError('different Overnight reservation exists')
        item = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'], jobs=row['jobs'],
            science_arms=12, mechanics_arms=4, infrastructure_arms=1,
            scored_seconds_per_arm=14400, maximum_new_concurrency=4,
            no_automatic_retry=True, no_requeue=True,
            science_gpu_hours=48, mechanics_gpu_hours=4 / 6,
            maximum_allocation_gpu_hours=12 * (4 + 35 / 60) + 4 * 25 / 60 + 5 / 60)
        data['active_allocations'] = [r for r in active if r.get('experiment') != EXPERIMENT] + [item]
        save(path, data)


def runtime_check(local):
    runtime = json.loads((ROOT / 'lab/correlated_proposals/runtime.json').read_text())
    python = runtime['python']
    names = list(runtime['versions']) + ['scipy']
    code = ('import importlib.metadata as m,json;print(json.dumps({n:m.version(n) '
            'for n in ' + repr(names) + '}))')
    versions = json.loads(ssh(shlex.join([python, '-c', code])))
    if versions != dict(runtime['versions'], scipy='1.17.1'):
        raise ValueError('Overnight scientific runtime version drift')
    receipt = dict(python=python, versions=versions, no_jax_import=True)
    if (local / 'runtime-versions.json').exists():
        if json.loads((local / 'runtime-versions.json').read_text()) != receipt:
            raise ValueError('scientific runtime receipt differs')
    else:
        frozen(local / 'runtime-versions.json', receipt)
    return python


def upload(local, remote, source):
    receipt = dict(source=source, remote_root=str(remote))
    if (local / 'uploaded.json').exists():
        if json.loads((local / 'uploaded.json').read_text()) != receipt:
            raise ValueError('uploaded source identity differs')
        return
    keys = ['infra-smoke'] + [f'mechanics-{i}' for i in range(4)] + [f'arm-{i}' for i in range(12)]
    dirs = [remote, remote / 'repo', remote / 'raw'] + [
        remote / key / part for key in keys for part in ('control', 'logs')]
    ssh('set -euo pipefail; umask 077; mkdir -p ' + shlex.join(map(str, dirs)))
    for name in ('source.tar.gz', 'manifest.json'):
        send(local / name, remote / name)
    code = ('import tarfile,json,hashlib;from pathlib import Path;r=Path(' + repr(str(remote)) + ');'
            'tarfile.open(r/"source.tar.gz").extractall(r/"repo",filter="data");'
            'm=json.loads((r/"manifest.json").read_text());'
            'assert all(hashlib.sha256((r/"repo"/n).read_bytes()).hexdigest()==h for n,h in m.items())')
    ssh(shlex.join(['/usr/bin/python3', '-c', code]))
    frozen(local / 'uploaded.json', receipt)


def send_decision(local, remote):
    path = local / 'decision.json'
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    target = remote / 'decision.json'
    existing = ssh('if test -e ' + shlex.quote(str(target)) +
                   '; then sha256sum ' + shlex.quote(str(target)) + '; fi').decode().strip()
    if existing:
        if existing.split()[0] != digest:
            raise ValueError('remote decision differs')
    else:
        send(path, target)

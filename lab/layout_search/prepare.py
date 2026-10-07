"""Freeze the four-lane overnight schedule and exact held-submit specifications."""
import argparse
from datetime import datetime
import hashlib
import json
from pathlib import Path
import secrets
import shlex
import shutil

from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.r3_replay.plan import PYTHON
from .algorithm import METHODS


def prepare(out, remote, cutoff):
    repo = Path.cwd()
    paths = [repo / 'lab/__init__.py', repo / 'lab/r3_replay/__init__.py',
             repo / 'lab/r3_replay/seeds.py', repo / 'lab/qn_portfolio/__init__.py',
             repo / 'lab/qn_portfolio/batched_lbfgsb.py']
    paths += sorted((repo / 'lab/layout_search').glob('*.py'))
    paths += sorted((repo / 'lab/campaigns').glob('*.py'))
    files = {}
    for path in paths:
        name = path.relative_to(repo).as_posix()
        target = out / 'repo' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        files[name] = hashlib.sha256(target.read_bytes()).hexdigest()
    source = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    row = dict(experiment='LAYOUT-20261006', source_sha256=source, files=files,
               ssh_alias='mlcloud-galvani', cluster='galvani', user='gfh527', account='gehler',
               partition='a100-galvani', qos='normal', cutoff_unix=cutoff,
               stages=[[f'screen-c{c + 1}', c, 3600] for c in (0, 2, 4, 8)] +
                      [['full-c1', 0, 14400], ['full-c9', 8, 14400]])
    (out / 'plan.json').write_text(json.dumps(row, indent=2))
    for method in METHODS:
        task = 'layout-20261006-' + method
        campaign = remote / 'tasks' / method
        nonce = task + '-' + secrets.token_hex(4)
        draft = SlurmJobSpec(task_id=task, experiment=row['experiment'], submission_nonce=nonce,
            cluster=row['cluster'], user=row['user'], account=row['account'], partition=row['partition'],
            qos=row['qos'], job_name=nonce, campaign_dir=campaign,
            stdout_path=campaign / 'logs/%j.out', stderr_path=campaign / 'logs/%j.err',
            result_path=campaign / 'result.json', source_sha256=source, script_sha256='0' * 64,
            nodes=1, tasks=1, gpus=1, cpus=4, memory='32G', time_limit='15:00:00',
            controller_timeout_seconds=16 * 3600)
        command = shlex.join([PYTHON, '-m', 'lab.layout_search.driver', '--plan', str(remote / 'plan.json'),
                              '--method', method, '--out', str(draft.result_path)])
        batch = ('#!/usr/bin/env bash\n' +
            ''.join(f'#SBATCH --{k}={v}\n' for k, v in {
                'job-name': nonce, 'account': draft.account, 'partition': draft.partition, 'qos': draft.qos,
                'comment': nonce, 'nodes': 1, 'ntasks': 1, 'gpus': 1, 'cpus-per-task': 4, 'mem': '32G',
                'time': draft.time_limit, 'output': draft.stdout_path, 'error': draft.stderr_path,
                'chdir': campaign}.items()) +
            'set -euo pipefail\numask 077\n' +
            f'export PYTHONPATH={shlex.quote(str(remote / "repo"))}\n' +
            f'export LAYOUT_SOURCE_SHA256={source}\n' +
            f'exec {command}\n').encode()
        spec = SlurmJobSpec.from_dict({**draft.as_dict(), 'script_sha256': hashlib.sha256(batch).hexdigest()})
        control = out / 'tasks' / method / 'control'
        control.mkdir(parents=True, exist_ok=False)
        (control.parent / 'logs').mkdir()
        (control / 'job.sbatch').write_bytes(batch)
        (control / 'spec.json').write_text(json.dumps(spec.as_dict(), indent=2))
    prepare_smoke_plan(out / 'infra/control', task_id='layout-20261006-infra',
        submission_nonce='layout-20261006-infra-' + secrets.token_hex(4), cluster=row['cluster'],
        user=row['user'], account=row['account'], partition=row['partition'], qos=row['qos'],
        remote_campaign=remote / 'infra', remote_root=remote / 'repo', remote_python=PYTHON,
        source_sha256=source)
    (out / 'infra/logs').mkdir()
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--remote', type=Path, required=True)
    p.add_argument('--cutoff', required=True)
    a = p.parse_args()
    print(json.dumps(prepare(a.out, a.remote, datetime.fromisoformat(a.cutoff).timestamp())))


if __name__ == '__main__':
    main()

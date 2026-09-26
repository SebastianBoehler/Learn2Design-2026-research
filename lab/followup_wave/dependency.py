"""Freeze verified afterok barriers for at most three campaign predecessors."""
from dataclasses import replace
import hashlib
import json
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save


def parent(identity):
    return {key: identity[key] for key in
        ('job_id', 'cluster', 'user', 'account', 'job_name')}


def attach(local, spec, predecessors):
    parents = [parent(identity) for identity in predecessors]
    if (not 1 <= len(parents) <= 3 or
            len({item['job_id'] for item in parents}) != len(parents) or
            any(not str(item['job_id']).isdigit() or
                any(item[key] != getattr(spec, key) for key in ('cluster', 'user', 'account'))
                for item in parents)):
        raise ValueError('dependency identity differs')
    batch = (local / 'job.sbatch').read_bytes()
    if b'#SBATCH --dependency=' in batch:
        raise ValueError('dependency already attached')
    clause = 'afterok:' + ':'.join(item['job_id'] for item in parents)
    batch = batch.replace(b'set -euo pipefail',
        f'#SBATCH --dependency={clause}\nset -euo pipefail'.encode(), 1)
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    (local / 'job.sbatch').write_bytes(batch)
    save(local / 'spec.json', spec.as_dict())
    frozen(local / 'prerequisite.json', dict(kind='afterok', parents=parents))
    return spec


def verify(local, spec, predecessors):
    expected = dict(kind='afterok', parents=[parent(item) for item in predecessors])
    if not predecessors:
        if (local / 'prerequisite.json').exists() or b'#SBATCH --dependency=' in (local / 'job.sbatch').read_bytes():
            raise ValueError('unexpected dependency')
        return
    if json.loads((local / 'prerequisite.json').read_text()) != expected:
        raise ValueError('dependency receipt differs')
    clause = 'afterok:' + ':'.join(item['job_id'] for item in expected['parents'])
    lines = [line for line in (local / 'job.sbatch').read_text().splitlines()
             if line.startswith('#SBATCH --dependency=')]
    if lines != ['#SBATCH --dependency=' + clause]:
        raise ValueError('dependency batch differs')

"""Freeze exact afterany/afterok prerequisites before held submission."""
from dataclasses import replace
import hashlib

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save


def parent(identity, kind):
    if kind not in ('afterany', 'afterok'):
        raise ValueError('unsupported predecessor condition')
    return dict(kind=kind, **{key: identity[key] for key in
        ('job_id', 'cluster', 'user', 'account', 'job_name')})


def attach(local, spec, prerequisite):
    kind, job = prerequisite['kind'], prerequisite['job_id']
    if (kind not in ('afterany', 'afterok') or not str(job).isdigit() or
            any(prerequisite[k] != getattr(spec, k) for k in
                ('cluster', 'user', 'account'))):
        raise ValueError('prerequisite identity mismatch')
    batch = (local/'job.sbatch').read_bytes()
    if b'#SBATCH --dependency=' in batch:
        raise ValueError('dependency already frozen')
    batch = batch.replace(b'set -euo pipefail',
        f'#SBATCH --dependency={kind}:{job}\nset -euo pipefail'.encode(), 1)
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    (local/'job.sbatch').write_bytes(batch)
    save(local/'spec.json', spec.as_dict())
    frozen(local/'prerequisite.json', prerequisite)
    return spec

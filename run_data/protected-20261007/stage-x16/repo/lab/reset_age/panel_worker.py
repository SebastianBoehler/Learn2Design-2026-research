"""Seal/context admission before target construction and a charged start callback."""
import os
from pathlib import Path
from .panel_barrier import coordinate
from .panel_context import read_context, require_no_failure
from .panel_seal import require_seal
from .panel_setup import require_environment


def prepare_worker(source, topology, method, output):
    bases = require_seal()
    require_environment(os.environ)
    context_path = Path.cwd()/'confirmation-context.json'
    job = os.environ.get('SLURM_JOB_ID')
    context = read_context(context_path,source,topology,method,job)
    require_no_failure(Path(context['root']))
    expected = (Path.cwd()/'runtime_probe.json' if method is None
                else Path.cwd()/'raw'/f'{method}-result.json')
    if output.resolve() != expected:
        raise ValueError('confirmation output lies outside its registered block')
    def started(at):
        return coordinate(context_path,source,topology,context['method'],job,bases,at)
    return bases,started


def retain_cache_policy(runtime):
    from lab.campaigns.runtime_provenance import canonical_fingerprint, validate_runtime_provenance
    validate_runtime_provenance(runtime)
    payload = {k:v for k,v in runtime.items() if k != 'runtime_fingerprint'}
    payload['environment'] = dict(runtime['environment'], **{key:os.environ.get(key)
        for key in ('JAX_ENABLE_COMPILATION_CACHE','PYTHONDONTWRITEBYTECODE')})
    require_environment(payload['environment'])
    return dict(payload, runtime_fingerprint=canonical_fingerprint(payload))

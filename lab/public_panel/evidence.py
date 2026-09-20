"""Exact cutoff summaries and runtime gates for reusable public-prefix evidence."""
import math
from .protocol import PACKAGES, STOP_SECONDS, CHECKPOINTS

EVALUATOR = '96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68'


def runtime_gate(runtime):
    from lab.campaigns.runtime_provenance import validate_runtime_provenance
    validate_runtime_provenance(runtime, expected_evaluator=EVALUATOR)
    jax = runtime['jax']
    if (not jax['enable_x64'] or jax['default_backend'] != 'gpu'
            or len(jax['devices']) != 1
            or jax['devices'][0]['device_kind'] != 'NVIDIA A100-PCIE-40GB'):
        raise ValueError('public panel needs one float64 A100')
    pins = {name.split('[')[0]: version for name,version in (p.split('==') for p in PACKAGES)}
    pins.update({name:pins['jax'] for name in ('jaxlib','jax-cuda13-plugin','jax-cuda13-pjrt')})
    if any(runtime['resolved_distributions'][name]['version'] != version
           for name,version in pins.items()):
        raise ValueError('public panel dependency pin differs')


def checkpoints(trace):
    previous = -1.
    for row in trace:
        t = row['seconds']
        if (not math.isfinite(t) or t < previous or len(row['losses']) != len(row['feasible'])
                or any(type(v) is not bool for v in row['feasible'])):
            raise ValueError('invalid public panel trace')
        previous = t
    return {str(cutoff): min((loss for row in trace if row['seconds'] <= cutoff
        for loss,feasible in zip(row['losses'],row['feasible'],strict=True)
        if feasible and loss is not None and math.isfinite(loss)), default=None)
        for cutoff in CHECKPOINTS}


def validate_result(row):
    from .protocol import ZIP_SHA, NOMINAL_SECONDS, assignment
    from .context import require_base
    if (row['status'] != 'success' or row['zip_sha256'] != ZIP_SHA
            or row['assignment'] != assignment(row['lane'],row['index'])
            or row['nominal_seconds'] != NOMINAL_SECONDS
            or row['stop_seconds'] != STOP_SECONDS or row['entry_eval_count'] != 0
            or not STOP_SECONDS <= row['scored_seconds'] <= STOP_SECONDS+30
            or row['eval_count'] <= 1024 or not row.get('scoring_started_at')):
        raise ValueError('incomplete public prefix')
    runtime_gate(row['runtime'])
    require_base(row['assignment']['official_run'],row['identity'])
    values = checkpoints(row['trace'])
    if values[str(STOP_SECONDS)] is None:
        raise ValueError('public prefix has no feasible endpoint')
    if not row['trace'] or row['trace'][-1]['seconds'] < STOP_SECONDS-30:
        raise ValueError('public prefix ended early')
    return dict(checkpoints=values, full_budget=False, promotion_authorized=False)

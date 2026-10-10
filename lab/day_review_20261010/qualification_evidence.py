"""Local receipt/history verification; never constructs or evaluates Objective."""
import hashlib
import json
from pathlib import Path

import numpy as np

from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.day_review_20261010.history import feasible_receipt, read_histories
from lab.day_review_20261010.runtime import validate_compatibility, validate_gpu


def sha(path):
    value = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            value.update(chunk)
    return value.hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def require(predicate, message):
    if not predicate:
        raise ValueError(message)


def array(value):
    data = np.asarray(value['values'], float)
    status = np.asarray(value['status'])
    require(data.shape == status.shape, 'numeric trace status shape mismatch')
    require(np.isin(status, ('finite', 'nan', 'positive-infinity', 'negative-infinity')).all(),
            'numeric trace status is unknown')
    require(np.isfinite(data[status == 'finite']).all(), 'numeric trace finite values are missing')
    data[status == 'nan'] = np.nan
    data[status == 'positive-infinity'] = np.inf
    data[status == 'negative-infinity'] = -np.inf
    return data


def vector_sha(values):
    return hashlib.sha256(np.ascontiguousarray(values, dtype=np.float64).tobytes()).hexdigest()


def history_index(histories):
    index = {}
    for position, params in enumerate(histories['params_history']):
        if params is not None:
            index.setdefault(vector_sha(params), []).append(position)
    return index


def matched_call(params, losses, feasible, histories, index, start=0, end=np.inf):
    for position in index.get(vector_sha(params), []):
        p = np.asarray(histories['params_history'][position])
        l = np.atleast_1d(histories['loss_history'][position])
        f = np.atleast_1d(histories['is_feasible_history'][position])
        t = float(histories['time_steps'][position])
        if (p.shape == params.shape and np.array_equal(p, params, equal_nan=True)
                and np.array_equal(l, losses, equal_nan=True) and np.array_equal(f, feasible)
                and start - 1e-6 <= t <= end + 1e-6):
            return position
    raise ValueError('producer trace evaluation cannot be matched to saved Objective history')


def observed(observation, histories, index):
    from .history_matching import observed_in_order
    return observed_in_order(observation, histories, index, array, matched_call)


def receipts(directory, spec_path):
    directory = Path(directory)
    spec = SlurmJobSpec.from_dict(read(spec_path))
    require((spec.cluster, spec.user, spec.account) == ('galvani', 'gfh527', 'gehler'), 'scope mismatch')
    identity = read(directory / 'identity.json')
    require(str(identity['job_id']).isdigit() and identity == spec.identity(str(identity['job_id'])),
            'durable exact job identity mismatch')
    terminal, outcome = read(directory / 'terminal.json'), read(directory / 'control/outcome.json')
    for key, expected in identity.items():
        if key != 'schema':
            require(terminal.get(key) == expected, f'terminal identity mismatch: {key}')
    for key in ('job_id', 'task_id', 'submission_nonce', 'cluster', 'user', 'source_sha256', 'script_sha256'):
        require(outcome.get(key) == identity[key], f'controller identity mismatch: {key}')
    require(terminal.get('state') == outcome.get('state') == 'COMPLETED', 'worker/controller not completed')
    require(terminal.get('exit_code') == outcome.get('exit_code') == '0:0', 'worker/controller exit failed')
    require(outcome.get('status') == 'success', 'controller did not succeed')
    result = read(directory / 'result.json')
    require(sha(directory / 'result.json') == terminal['result_sha256'] == outcome['result_sha256'],
            'immutable result hash mismatch')
    require(result.get('task_id') == spec.task_id and result.get('status') == 'success', 'result not successful')
    require(sha(directory / 'control/job.sbatch') == spec.script_sha256, 'batch bytes mismatch')
    require(result.get('job_id') == identity['job_id'], 'result job ID mismatch')
    return spec, result


def qualification(directory, result):
    directory = Path(directory)
    worker = read(directory / 'control/worker-manifest.json')
    require(result['kind'] == worker['kind'] == 'qualification', 'not a qualification sample')
    require(result['budget_seconds'] == worker['budget_seconds'] == 2100, 'qualification horizon mismatch')
    require((result['topology_seed'], result['optimizer_seed']) == (375474331, 2026101003), 'engineering seeds mismatch')
    require(result['manifest_sha256'] == sha(directory / 'control/worker-manifest.json'), 'worker manifest hash mismatch')
    require(result['worker_sources'] == worker['sources'], 'executed worker closure mismatch')
    require(result['package_sha256'] == worker['package_sha256']
            and result['package_members'] == worker['package_members'], 'package member/ZIP identity mismatch')
    runtime = read(directory / 'runtime.json')
    require(result['runtime_sha256'] == sha(directory / 'runtime.json'), 'runtime hash mismatch')
    require(runtime['status'] == 'success' and runtime['objective_calls'] == 0, 'runtime admission mismatch')
    require(runtime['job_id'] == result['job_id'], 'runtime job ID mismatch')
    validate_gpu(runtime['full_runtime'], runtime['allocated_cuda'])
    validate_compatibility(runtime['runtime_compatibility'], worker['runtime_compatibility'])
    require(result['history_sha256'] == sha(directory / 'history.npz'), 'full history hash mismatch')
    histories, metadata = read_histories(directory / 'history.npz')
    for key in ('task_id', 'package_sha256', 'manifest_sha256', 'worker_sources_sha256',
                'phase_log', 'save_config', 'missing_trace_fields', 'emitted_traces'):
        require(metadata[key] == result[key], f'history metadata mismatch: {key}')
    receipt = feasible_receipt(histories, 2100)
    for key in ('best_feasible_loss', 'curve', 'best_location', 'best_raw'):
        require(receipt[key] == result[key], f'feasible receipt mismatch: {key}')
    times = np.asarray(histories['time_steps'], float)
    require(np.isfinite(times).all() and np.all(np.diff(times) >= 0) and np.all((times >= 0) & (times <= 2100)),
            'saved Objective times exceed horizon or reverse')
    evaluations = sum(np.asarray(row).size for row in histories['loss_history'] if row is not None)
    require(evaluations == result['eval_count'] == result['objective_evaluations'], 'saved evaluation count mismatch')
    require(len(times) == result['log_call_count'] and bool(result['curve']), 'incomplete/no-feasible histories')
    bounds = np.asarray(result['target_descriptor']['bounds'])
    bounded = np.asarray(result['best_bounded'])
    require(bounds.shape == (2, len(bounded)) and np.isfinite(bounded).all()
            and np.all(bounded >= bounds[0]) and np.all(bounded <= bounds[1]), 'best bounded receipt invalid')
    raw = np.asarray(result['best_raw'])
    mapped = bounds[0] + (bounds[1] - bounds[0]) / (1 + np.exp(-np.clip(raw, -709, 709)))
    require(np.allclose(mapped, bounded, rtol=2e-14, atol=2e-12), 'best coordinate mapping mismatch')
    return histories, history_index(histories)


def trace(directory, result, attribute):
    receipt = result['emitted_traces'][attribute]
    require(receipt['status'] == 'retained', f'{attribute} was not emitted')
    path = Path(directory) / receipt['path']
    require(path.parent == Path(directory) and path.name in ('candidate-trace.json', 'relock-trace.json'),
            'trace artifact path mismatch')
    require(sha(path) == receipt['sha256'] and path.stat().st_size == receipt['bytes'], 'trace artifact hash mismatch')
    return read(path)

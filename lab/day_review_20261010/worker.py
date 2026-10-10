"""Unchanged packaged optimizer with terminal full-history retention."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
import time

import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from lab.submission_clean.equivalence import archive_root, load_class
from .history import collect_histories, feasible_receipt, write_histories
from .manifest import digest, extract_package, timestamp, verify_sources


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat()


def start_allowed(manifest: dict, now: str) -> bool:
    actual = timestamp(now)
    if manifest['kind'] == 'science':
        return manifest['latest_start_utc'] is None or actual <= timestamp(manifest['latest_start_utc'])
    protocol = manifest['qualification_protocol']
    return timestamp(protocol['started_not_before_utc']) <= actual <= timestamp(protocol['latest_start_utc'])


def identity(manifest: dict, manifest_sha256: str, runtime_path: Path) -> dict:
    runtime = json.loads(runtime_path.read_text())
    return dict(schema='learn2design.day-review-result.v1', task_id=manifest['task_id'],
                job_id=runtime['job_id'], host=runtime['host'], user=runtime['user'],
                cluster=runtime['environment']['SLURM_CLUSTER_NAME'],
                kind=manifest['kind'], variant=manifest['variant'],
                topology_seed=manifest['topology_seed'], optimizer_seed=manifest['optimizer_seed'],
                budget_seconds=manifest['budget_seconds'], manifest_sha256=manifest_sha256,
                package_sha256=manifest['package_sha256'], package_members=manifest['package_members'],
                worker_sources=manifest['sources'], worker_sources_sha256=verify_sources(manifest),
                runtime_sha256=digest(runtime_path))


def skipped(manifest: dict, manifest_sha256: str, runtime_path: Path, started: str) -> dict:
    result = identity(manifest, manifest_sha256, runtime_path)
    result.update(status='deadline-skipped', worker_start_utc=started, eval_count=0,
                  objective_evaluations=0, scored_start_utc=None,
                  reason='actual worker start is outside the frozen protocol window')
    write_json_durable_no_clobber(Path(manifest['task_dir']) / 'deadline.json', dict(
        schema='learn2design.day-review-deadline.v1', task_id=manifest['task_id'],
        status='deadline-skipped', actual_start_utc=started, objective_calls=0,
        manifest_sha256=manifest_sha256, runtime_sha256=result['runtime_sha256']))
    write_json_durable_no_clobber(Path(manifest['task_dir']) / 'result.json', result)
    return result


def retain_emitted_traces(algorithm, result: dict, directory: Path) -> None:
    """Retain producer-emitted JSON records; never reconstruct final solver ancestry."""
    result['emitted_traces'] = {}
    for attribute, filename in (('candidate_trace', 'candidate-trace.json'),
                                ('relock_trace', 'relock-trace.json')):
        if not hasattr(algorithm, attribute):
            result['emitted_traces'][attribute] = dict(status='unavailable', reason='not emitted by optimizer')
            continue
        payload = getattr(algorithm, attribute)
        if not isinstance(payload, (dict, list)):
            raise ValueError(f'{attribute} must be a JSON-safe object or list')
        path = directory / filename
        write_json_durable_no_clobber(path, payload)  # Reject arrays, NaN, and other non-JSON values.
        result['emitted_traces'][attribute] = dict(status='retained', path=filename,
            sha256=digest(path), bytes=path.stat().st_size,
            attribution_scope='producer-emitted records; final solver lineage remains unavailable')
    if result['emitted_traces']['candidate_trace']['status'] == 'retained':
        result['missing_trace_fields'].pop('candidate_origins', None)
        result['acquisition_origin_status'] = 'producer-emitted candidate trace retained; semantic qualification separate'


def run(manifest: dict, manifest_sha256: str, runtime_path: Path, worker_start: str) -> dict:
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    package = extract_package(manifest)
    result = identity(manifest, manifest_sha256, runtime_path)
    result.update(worker_start_utc=worker_start, objective_evaluations=0, eval_count=0,
                  missing_trace_fields={
                      'candidate_origins': 'not emitted by unchanged optimizer',
                      'optimizer_states': 'moments, ages and PRNG state not emitted',
                      'candidate_parentage': 'not emitted; history index does not imply ancestry',
                      'synchronized_evaluation_return_times': 'not emitted; Objective timestamps only',
                      'individual_eval_types': 'not enabled in the retained SaveConfig'},
                  history_retention='terminal export of all saved histories; no periodic checkpoint')
    # Loading/imports do not evaluate Objective. Check again at the construction boundary.
    with archive_root(package):
        algorithm = load_class(package)()
        actual_start = utc_now()
        if not start_allowed(manifest, actual_start):
            return skipped(manifest, manifest_sha256, runtime_path, actual_start)
        result['objective_construct_start_utc'] = actual_start
        objective = Objective(UIFOProblem(size=3, topology_seed=manifest['topology_seed']),
                              max_time=manifest['budget_seconds'], verbose=0,
                              save_batched_params_history=True,
                              save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
        started = time.monotonic()
        result['optimize_start_utc'] = utc_now()
        error = None
        try:
            algorithm.optimize(objective, random_seed=manifest['optimizer_seed'])
        except BaseException as exc:
            error = exc
        result.update(optimize_return_utc=utc_now(), wall_seconds=time.monotonic() - started,
                      objective_seconds_at_return=float(objective.time_elapsed),
                      eval_count=int(objective.eval_count), objective_evaluations=int(objective.eval_count),
                      log_call_count=int(objective.log_call_count),
                      eval_type_counts={str(k): v for k, v in objective.eval_type_counts.items()},
                      phase_log=list(algorithm.phase_log), save_config=objective.save_config.to_dict(),
                      objective_metadata=objective.problem_spec,
                      status='success' if error is None else 'failed')
        # Read pinned dfbench's clock anchor after execution; never reset its budget.
        clock_anchor = objective._start_time
        result['scored_start_utc'] = (None if clock_anchor is None else
            dt.datetime.fromtimestamp(clock_anchor, dt.timezone.utc).isoformat())
        result['scored_start_source'] = 'dfbench Objective._start_time read after optimize'
        try:
            retain_emitted_traces(algorithm, result, Path(manifest['task_dir']))
        except BaseException as exc:
            result.update(status='failed', error=f'{type(exc).__name__}: {exc}',
                          history_retention='terminal export incomplete: invalid producer trace')
            write_json_durable_no_clobber(Path(manifest['task_dir']) / 'result.json', result)
            raise
        topology = result['objective_metadata']['params']['topology']
        library = package / 'assets/endpoint_library.json'
        entries = json.loads(library.read_text())['entries'] if library.is_file() else []
        result['target_descriptor'] = dict(
            topology=topology, topology_sha256=hashlib.sha256(topology.encode()).hexdigest(),
            endpoint_library_entries=len(entries),
            endpoint_library_matching_entries=sum(entry['topology'] == topology for entry in entries),
            n_params=int(objective.n_params), optimization_pairs=objective.optimization_pairs,
            bounds=np.asarray(objective.bounds).tolist())
        # Only materialization/mapping follows optimize; no further Objective calls.
        exported = time.monotonic()
        histories = collect_histories(objective)
        result.update(feasible_receipt(histories, manifest['budget_seconds']))
        result['best_seconds'] = (result['best_location']['objective_seconds']
                                  if result['best_location'] else None)
        if result['best_raw'] is not None:
            import jax.numpy as jnp
            result['best_bounded'] = np.asarray(
                objective._map_unbounded_to_bounded(jnp.asarray(result['best_raw']))).tolist()
        else:
            result['best_bounded'] = None
        metadata = {k: result[k] for k in ('task_id', 'package_sha256', 'manifest_sha256',
                    'worker_sources_sha256', 'save_config', 'phase_log', 'missing_trace_fields', 'emitted_traces')}
        history_path = Path(manifest['task_dir']) / 'history.npz'
        write_histories(history_path, histories, metadata)
        result.update(history_sha256=digest(history_path), history_bytes=history_path.stat().st_size,
                      export_seconds=time.monotonic() - exported, export_finished_utc=utc_now(),
                      history_rows={k: len(v) for k, v in histories.items()},
                      history_coordinate_space='unbounded' if objective.unbounded else 'bounded')
        if error is not None:
            result['error'] = f'{type(error).__name__}: {error}'
        if error is None and not result['curve']:
            result.update(status='failed', error='no finite feasible evaluation was retained')
    write_json_durable_no_clobber(Path(manifest['task_dir']) / 'result.json', result)
    if error is not None:
        raise error
    return result

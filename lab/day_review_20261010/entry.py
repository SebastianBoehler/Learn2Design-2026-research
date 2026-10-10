"""Fail-closed allocated performance entry; no cloud or scheduler operations."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from .manifest import load_manifest, verify_package, verify_sources
from .runtime import allocation_facts, collect_allocated_runtime, validate_allocation, validate_compatibility
from .worker import run, skipped, start_allowed, utc_now


def enter(manifest: dict, manifest_sha256: str) -> dict:
    os.umask(0o077)
    directory = Path(manifest['task_dir'])
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    (directory / 'admission.lock').mkdir(mode=0o700)  # Permanent no-retry tombstone.
    runtime_path = directory / 'runtime.json'
    row = dict(schema='learn2design.day-review-admission.v1', task_id=manifest['task_id'],
               kind=manifest['kind'], manifest_sha256=manifest_sha256,
               recorded_utc=utc_now(), objective_calls=0, status='failed')
    try:
        if any((directory / name).exists() for name in ('runtime.json', 'result.json', 'history.npz', 'package')):
            raise FileExistsError('worker output already exists')
        row.update(allocation_facts())
        validate_allocation(row, manifest['slurm'])
        row['worker_sources_sha256'] = verify_sources(manifest)
        verify_package(manifest)
        row.update(collect_allocated_runtime())
        validate_compatibility(row['runtime_compatibility'], manifest['runtime_compatibility'])
        row['worker_start_utc'] = utc_now()
        row['status'] = 'success' if start_allowed(manifest, row['worker_start_utc']) else 'deadline-skipped'
    except BaseException as error:
        row['error'] = f'{type(error).__name__}: {error}'
        write_json_durable_no_clobber(runtime_path, row)
        write_json_durable_no_clobber(directory / 'result.json', dict(
            schema='learn2design.day-review-result.v1', task_id=manifest['task_id'],
            kind=manifest['kind'], status='failed', error=row['error'],
            manifest_sha256=manifest_sha256, objective_evaluations=0, eval_count=0))
        raise
    write_json_durable_no_clobber(runtime_path, row)
    if row['status'] == 'deadline-skipped':
        return skipped(manifest, manifest_sha256, runtime_path, row['worker_start_utc'])
    try:
        return run(manifest, manifest_sha256, runtime_path, row['worker_start_utc'])
    except BaseException as error:
        if not (directory / 'result.json').exists():
            write_json_durable_no_clobber(directory / 'result.json', dict(
                schema='learn2design.day-review-result.v1', task_id=manifest['task_id'],
                kind=manifest['kind'], status='failed', error=f'{type(error).__name__}: {error}',
                manifest_sha256=manifest_sha256, objective_evaluations=None, eval_count=None,
                reason='worker failed before completing terminal retention; evaluation count unavailable'))
        raise


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--manifest-sha256', required=True)
    args = parser.parse_args()
    result = enter(load_manifest(args.manifest, args.manifest_sha256), args.manifest_sha256)
    print(json.dumps({k: result[k] for k in ('task_id', 'status', 'eval_count')}, sort_keys=True))
    if result['status'] == 'failed':
        raise RuntimeError(result['error'])


if __name__ == '__main__':
    main()

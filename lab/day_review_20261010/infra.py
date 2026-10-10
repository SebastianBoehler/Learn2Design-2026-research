"""Allocated zero-Objective source/hardware gate that supplies compatibility."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from .manifest import verify_sources
from .runtime import allocation_facts, collect_allocated_runtime, validate_allocation
from .worker import utc_now

SCHEMA = 'learn2design.day-review-infra.v1'


def probe(path: Path, expected_sha256: str) -> dict:
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError('infra manifest SHA-256 mismatch')
    manifest = json.loads(raw)
    if set(manifest) != {'schema', 'task_id', 'task_dir', 'sources', 'slurm'} or manifest['schema'] != SCHEMA:
        raise ValueError('infra manifest schema mismatch')
    directory = Path(manifest['task_dir'])
    if not directory.is_absolute() or directory.resolve() != directory:
        raise ValueError('infra task directory must be a canonical absolute path')
    target = dict(cluster='galvani', user='gfh527', account='gehler',
                  partition='a100-galvani', qos='normal', gpus=1, cpus=2, memory_mib=32768)
    if manifest['slurm'] != target:
        raise ValueError('infra Slurm target mismatch')
    os.umask(0o077)
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    (directory / 'admission.lock').mkdir(mode=0o700)
    result = dict(schema=SCHEMA, task_id=manifest['task_id'], manifest_sha256=expected_sha256,
                  recorded_utc=utc_now(), objective_calls=0, status='failed', worker_sources=manifest['sources'])
    try:
        result.update(allocation_facts())
        validate_allocation(result, manifest['slurm'])
        result['worker_sources_sha256'] = verify_sources(manifest)
        result.update(collect_allocated_runtime())
        result['status'] = 'success'
    except BaseException as error:
        result['error'] = f'{type(error).__name__}: {error}'
        raise
    finally:
        write_json_durable_no_clobber(directory / 'result.json', result)
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--manifest-sha256', required=True)
    args = parser.parse_args()
    print(json.dumps(probe(args.manifest, args.manifest_sha256), sort_keys=True))


if __name__ == '__main__':
    main()

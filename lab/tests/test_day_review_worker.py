"""Retention and admission checks using actual retained campaign evidence."""
from __future__ import annotations

import copy
import json
from pathlib import Path

import numpy as np
import pytest

from lab.day_review_20261010 import manifest as contract
from lab.day_review_20261010.history import FIELDS, feasible_receipt, read_histories, write_histories
from lab.day_review_20261010.runtime import validate_allocation, validate_compatibility, validate_gpu
from lab.day_review_20261010.worker import retain_emitted_traces, start_allowed
from lab.campaigns.runtime_provenance import ENVIRONMENT_KEYS

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / 'run_data/policies-20261007/raw/claude-recovery-20261009-1838/tasks'
TASK = RAW / 'x14-mal4v4-1515647314-20261013-retry1'
PREPARED = ROOT / 'run_data/day-review-20261010/prepared/mal5-old-library'


@pytest.fixture
def receipt():
    return json.loads((TASK / 'runtime.json').read_text())


@pytest.fixture
def endpoint():
    return json.loads((TASK / 'result.json').read_text())


def package_identity():
    actual = json.loads((PREPARED / 'manifest.json').read_text())
    return dict(package_zip=str(PREPARED / 'package.zip'),
                package_sha256=actual['package_sha256'], package_members=actual['members'])


def sources():
    return {str(ROOT / name): contract.digest(ROOT / name) for name in contract.SOURCE_FILES}


def test_actual_optimizer_zip_and_each_member_are_exact():
    value = package_identity()
    contract.verify_package(value)
    value['package_members']['submission.py'] = '0' * 64
    with pytest.raises(ValueError, match='package member SHA-256'):
        contract.verify_package(value)


def test_source_closure_cannot_omit_executed_driver_or_drift(tmp_path):
    value = dict(sources=sources())
    assert len(contract.verify_sources(value)) == 64
    del value['sources'][str(ROOT / 'lab/day_review_20261010/history.py')]
    with pytest.raises(ValueError, match='omits an executed module'):
        contract.verify_sources(value)
    retained = tmp_path / 'retained-submission.py'
    retained.write_bytes((ROOT / 'run_data/structgen-20261009/mal5-v4c4/package/submission.py').read_bytes())
    value = dict(sources={**sources(), str(retained): contract.digest(retained)})
    retained.write_bytes(retained.read_bytes() + b'\n')
    with pytest.raises(ValueError, match='source SHA-256'):
        contract.verify_sources(value)


def test_actual_retained_arrays_roundtrip_byte_exact_without_pickle(tmp_path, endpoint):
    histories = {name: [] for name in FIELDS}
    histories.update(params_history=[np.asarray(endpoint['best_bounded'])],
                     loss_history=[np.asarray(endpoint['best_feasible_loss'])],
                     is_feasible_history=[np.asarray(True)],
                     time_steps=[np.asarray(endpoint['best_seconds'])])
    # Existing real ragged-compatible numerical data exercises a large matrix, too.
    fixture = ROOT / 'run_data/next-wave/retained-20260925/arms/5/r-freeze-trace.npz'
    with np.load(fixture, allow_pickle=False) as retained:
        histories['grad_history'] = [None, retained['trace'], None]
    metadata = dict(phase_log=endpoint['phase_log'], fixture_result_sha256=contract.digest(TASK / 'result.json'))
    path = tmp_path / 'history.npz'
    write_histories(path, histories, metadata)
    recovered, recovered_metadata = read_histories(path)
    assert recovered_metadata == metadata
    for name, rows in histories.items():
        assert len(recovered[name]) == len(rows)
        for expected, actual in zip(rows, recovered[name]):
            if expected is None:
                assert actual is None
            else:
                expected = np.asarray(expected)
                assert actual.shape == expected.shape and actual.dtype == expected.dtype
                assert actual.tobytes() == expected.tobytes()
    with np.load(path, allow_pickle=False) as archive:
        assert all(not archive[name].dtype.hasobject for name in archive.files)
    original_sha = contract.digest(path)
    with pytest.raises(FileExistsError):
        write_histories(path, histories, metadata)
    assert contract.digest(path) == original_sha


def test_actual_endpoint_feasibility_receipt_preserves_full_precision(endpoint):
    histories = {name: [] for name in FIELDS}
    histories.update(params_history=[np.asarray(endpoint['best_bounded'])],
                     loss_history=[endpoint['best_feasible_loss']], is_feasible_history=[True],
                     time_steps=[endpoint['best_seconds']])
    result = feasible_receipt(histories, 14400)
    assert result['best_feasible_loss'] == endpoint['best_feasible_loss']
    assert result['best_location'] == dict(history_index=0, batch_index=0,
                                         objective_seconds=endpoint['best_seconds'])
    assert result['best_raw'] == endpoint['best_bounded']
    assert result['curve'] == [[endpoint['best_seconds'], endpoint['best_feasible_loss']]]
    histories['time_steps'] = [14400.01]
    with pytest.raises(ValueError, match='outside the scored budget'):
        feasible_receipt(histories, 14400)


def test_retained_allocated_identity_and_wrong_hardware_fail_closed(receipt):
    target = dict(cluster='galvani', user='gfh527', account='gehler',
                  partition='a100-galvani', qos='normal', gpus=1, cpus=2, memory_mib=32768)
    facts = dict(job_id=receipt['job_id'], host=receipt['host'], user='gfh527',
                 environment=receipt['environment'], cgroup=receipt['cgroup'])
    validate_allocation(facts, target)
    for field, value in (('SLURM_MEM_PER_NODE', '16384'), ('SLURM_JOB_GPUS', '4,5'),
                         ('JAX_PLATFORMS', 'cpu'), ('SLURM_JOB_USER', 'other')):
        changed = copy.deepcopy(facts)
        changed['environment'][field] = value
        with pytest.raises(ValueError):
            validate_allocation(changed, target)
    facts['host'] = 'galvani-cn213'
    with pytest.raises(ValueError, match='cn213'):
        validate_allocation(facts, target)


def test_physical_gpu_inventory_selects_allocated_pci_not_first_row(receipt):
    name, uuid, pci, memory, driver = [part.strip() for part in receipt['nvidia_smi'].split(',')]
    actual = ', '.join((name, uuid, memory.split()[0], driver, '8.0', pci))
    runtime = dict(jax=dict(default_backend='gpu', enable_x64=True,
                           devices=[dict(platform='gpu', device_kind=receipt['jax_devices'][0]['kind'])]),
                   nvidia_smi='NVIDIA A100-SXM4-80GB, GPU-unallocated, 81920, 580.173.02, 8.0, 00000000:82:00.0\n' + actual)
    allocated = dict(pci_bus_id='0000:81:00.0', visible_ordinal=0)
    assert validate_gpu(runtime, allocated)['uuid'] == uuid
    for old, new in (('40960', '81920'), ('A100-PCIE-40GB', 'A100-SXM4-80GB')):
        changed = copy.deepcopy(runtime)
        changed['nvidia_smi'] = actual.replace(old, new)
        with pytest.raises(ValueError):
            validate_gpu(changed, allocated)
    runtime['jax']['default_backend'] = 'cpu'
    with pytest.raises(ValueError):
        validate_gpu(runtime, allocated)


def test_runtime_software_drift_and_actual_start_cutoff(receipt):
    expected = dict(python=receipt['python'], package_versions=receipt['packages'],
                    package_identities={'dfbench': {'normalized_record_sha256': 'retained-binding'}},
                    evaluator_sources={'dfbench': 'retained-source', 'differometor': 'retained-source'},
                    environment=receipt['environment'], driver_version='580.173.02', cuda_major=13,
                    os={'id': 'rocky'})
    actual = copy.deepcopy(expected)
    validate_compatibility(actual, expected)
    actual['package_versions']['dfbench'] = 'different'
    with pytest.raises(ValueError, match='dfbench'):
        validate_compatibility(actual, expected)
    actual = copy.deepcopy(expected)
    actual['package_identities']['dfbench']['normalized_record_sha256'] = 'same-version-rebuild'
    with pytest.raises(ValueError, match='package_identities'):
        validate_compatibility(actual, expected)
    science = dict(kind='science', latest_start_utc=contract.DEADLINE)
    assert start_allowed(science, '2026-10-10T14:15:00Z')
    assert not start_allowed(science, '2026-10-10T14:15:00.000001Z')
    qualification = dict(kind='qualification', qualification_protocol=dict(
        started_not_before_utc='2026-10-10T15:00:00Z', latest_start_utc='2026-10-10T16:00:00Z'))
    assert start_allowed(qualification, '2026-10-10T15:30:00Z')
    assert not start_allowed(qualification, '2026-10-10T14:59:59Z')


def test_frozen_manifest_binds_real_package_budget_and_dependency_policy(tmp_path, receipt):
    versions = {name: receipt['packages'][name] for name in contract.PACKAGE_VERSIONS}
    value = dict(schema=contract.SCHEMA, task_id='future-source-gate', kind='science', variant='MAL5-old',
        topology_seed=1515647314, optimizer_seed=20261013, budget_seconds=14400,
        task_dir=str(tmp_path.resolve()), latest_start_utc=contract.DEADLINE,
        sources=sources(), **package_identity(),
        slurm=dict(cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
                   qos='normal', gpus=1, cpus=2, memory_mib=32768),
        runtime_compatibility=dict(python=receipt['python'], package_versions=versions,
            package_identities={name: dict(version=version, normalized_record_sha256='2' * 64,
                                          metadata_sha256='3' * 64) for name, version in versions.items()},
            evaluator_sources={'dfbench': '0' * 64, 'differometor': '1' * 64},
            driver_version='580.173.02', cuda_major=13, os={'id': 'fixture-policy'},
            environment={key: receipt['environment'].get(key) for key in ENVIRONMENT_KEYS
                         if key != 'CUDA_VISIBLE_DEVICES'}))
    # Fingerprint values here are admission inputs, not claimed evaluator measurements.
    path = tmp_path / 'worker.json'
    path.write_text(json.dumps(value))
    assert contract.load_manifest(path, contract.digest(path)) == value
    with pytest.raises(ValueError, match='manifest SHA-256'):
        contract.load_manifest(path, '0' * 64)
    for key, wrong in (('budget_seconds', 2100), ('latest_start_utc', '2026-10-10T15:15:00Z')):
        changed = copy.deepcopy(value)
        changed[key] = wrong
        with pytest.raises(ValueError):
            contract.validate_manifest(changed)
    del value['runtime_compatibility']['package_versions']['dfbench']
    value['runtime_compatibility']['package_versions']['unexpected'] = '1'
    with pytest.raises(ValueError, match='package versions'):
        contract.validate_manifest(value)


def test_qualification_requires_fixed_2100_seconds_without_changing_science(tmp_path, receipt):
    value = dict(schema=contract.SCHEMA, task_id='future-mechanics-gate', kind='qualification',
        variant='MAL5-old', topology_seed=1515647314, optimizer_seed=20261013, budget_seconds=2100,
        task_dir=str(tmp_path.resolve()), sources=sources(), **package_identity(),
        qualification_protocol=dict(id='phase-transition-v2', budget_seconds=2100,
            started_not_before_utc='2026-10-10T08:00:00Z', latest_start_utc='2026-10-10T13:00:00Z'),
        slurm=dict(cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
                   qos='normal', gpus=1, cpus=2, memory_mib=32768),
        runtime_compatibility=dict(python=receipt['python'],
            package_versions={name: receipt['packages'][name] for name in contract.PACKAGE_VERSIONS},
            package_identities={name: dict(version=receipt['packages'][name], normalized_record_sha256='2' * 64,
                metadata_sha256='3' * 64) for name in contract.PACKAGE_VERSIONS},
            evaluator_sources={'dfbench': '0' * 64, 'differometor': '1' * 64},
            driver_version='580.173.02', cuda_major=13, os={'id': 'fixture-policy'},
            environment={key: receipt['environment'].get(key) for key in ENVIRONMENT_KEYS
                         if key != 'CUDA_VISIBLE_DEVICES'}))
    contract.validate_manifest(value)
    for budget in (600, 2099, 2101, 14400):
        changed = copy.deepcopy(value)
        changed['budget_seconds'] = budget
        changed['qualification_protocol']['budget_seconds'] = budget
        with pytest.raises(ValueError, match='explicit 2100-second protocol'):
            contract.validate_manifest(changed)
    changed = copy.deepcopy(value)
    changed['qualification_protocol']['budget_seconds'] = 600
    with pytest.raises(ValueError, match='explicit 2100-second protocol'):
        contract.validate_manifest(changed)


def test_actual_emitted_json_is_retained_and_invalid_trace_fails(tmp_path, endpoint):
    from types import SimpleNamespace
    # Exercise producer JSON transport with unchanged actual retained scalar/list data.
    algorithm = SimpleNamespace(candidate_trace={'retained_endpoint_fixture': endpoint['curve']})
    result = dict(missing_trace_fields={'candidate_origins': 'unavailable', 'candidate_parentage': 'unavailable'})
    retain_emitted_traces(algorithm, result, tmp_path)
    trace = result['emitted_traces']['candidate_trace']
    assert trace['sha256'] == contract.digest(tmp_path / 'candidate-trace.json')
    assert json.loads((tmp_path / 'candidate-trace.json').read_text()) == algorithm.candidate_trace
    assert result['emitted_traces']['relock_trace']['status'] == 'unavailable'
    assert 'candidate_origins' not in result['missing_trace_fields']
    assert result['missing_trace_fields']['candidate_parentage'] == 'unavailable'
    invalid = tmp_path / 'invalid'
    invalid.mkdir()
    algorithm.candidate_trace = {'non_json_array': np.asarray(endpoint['best_bounded'])}
    with pytest.raises(TypeError):
        retain_emitted_traces(algorithm, dict(missing_trace_fields={}), invalid)
    assert not (invalid / 'candidate-trace.json').exists()

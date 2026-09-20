"""Cross-allocation matching preserves package differences and hardware provenance."""
import copy
import pytest
from lab.tests.panel_fixtures import runtime, resign


def test_physical_ids_and_installer_record_bytes_are_not_compatibility_fields():
    from lab.reset_age.panel_runtime import compare_runtime
    a = runtime()
    b = copy.deepcopy(a)
    b['environment']['CUDA_VISIBLE_DEVICES'] = '2'
    b['jax']['devices'][0]['id'] = 2
    b['nvidia_smi'] = b['nvidia_smi'].replace('11111111','22222222').replace('01:00','03:00')
    b['resolved_distributions']['numpy']['record_sha256'] = 'e'*64
    assert compare_runtime(a, resign(b))['passed']
    assert a['runtime_fingerprint'] != b['runtime_fingerprint']


@pytest.mark.parametrize('field', ['package', 'cuda', 'driver', 'precision', 'environment', 'python'])
def test_material_drift_is_rejected_even_with_a_valid_runtime_fingerprint(field):
    from lab.reset_age.panel_runtime import compare_runtime
    a = runtime()
    b = copy.deepcopy(a)
    if field == 'package': b['packages']['numpy']['normalized_record_sha256'] = 'f'*64
    if field == 'cuda': b['resolved_distributions']['jax-cuda13-plugin']['version'] = 'changed'
    if field == 'driver': b['nvidia_smi'] = b['nvidia_smi'].replace('580.173.02', '580.174.00')
    if field == 'precision': b['jax']['enable_x64'] = False
    if field == 'environment': b['environment']['XLA_FLAGS'] = '--changed'
    if field == 'python': b['process']['python'] = '3.12.0'
    with pytest.raises(ValueError): compare_runtime(a, resign(b))


def test_missing_cuda_inventory_and_unhashed_runtime_are_rejected():
    from lab.reset_age.panel_runtime import compare_runtime
    a = runtime()
    b = copy.deepcopy(a)
    del b['resolved_distributions']['jax-cuda13-plugin']
    with pytest.raises(ValueError): compare_runtime(a, resign(b))
    a['process']['python'] = 'changed-without-rehash'
    with pytest.raises(ValueError): compare_runtime(a, a)


@pytest.mark.parametrize('damage',['blank_gpu','unknown_cuda','wrong_version'])
def test_two_matching_incomplete_or_unpinned_runtimes_are_rejected(damage):
    from lab.reset_age.panel_runtime import compare_runtime
    row = runtime()
    if damage == 'blank_gpu': row['nvidia_smi'] = 'NVIDIA A100-PCIE-40GB, , , , , '
    if damage == 'unknown_cuda':
        row['jax']['devices'][0].update(platform_version='unknown',runtime_type='unknown')
    if damage == 'wrong_version': row['resolved_distributions']['numpy']['version'] = '1.0.0'
    resign(row)
    with pytest.raises(ValueError): compare_runtime(row,row)


def test_shared_persistent_compilation_cache_is_forbidden_even_when_lanes_match():
    from lab.reset_age.panel_runtime import compare_runtime
    row = runtime()
    row['environment']['JAX_ENABLE_COMPILATION_CACHE'] = 'true'
    resign(row)
    with pytest.raises(ValueError): compare_runtime(row,row)

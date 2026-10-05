"""Measured update semantics, synchronous timing and exact-device sampling."""
import json
import subprocess
from types import SimpleNamespace
import jax
import jax.numpy as jnp
import numpy as np
import pytest
from lab.telemetry.optimizer_health import summarize
from lab.telemetry.runtime_profile import RuntimeProfile
from lab.analysis.gradient_de_health import profile


def test_health_distinguishes_gradient_from_actual_bounded_step():
    before = np.array([[0.,.5],[1.,.5]])
    gradient = np.array([[3.,4.],[np.nan,0.]])
    row = summarize(before=before,after=before,gradient=gradient,
        coordinates='unit',bounds=[[0.,0.],[1.,1.]],clip_norm=1.,
        moments=dict(m=np.zeros_like(before),v=np.zeros_like(before)),ages=np.array([1,9]))
    assert row['unchanged_rows']==2 and row['exact_boundary_fraction']==.5
    assert row['gradient_nonfinite_coordinates']==1
    assert row['gradient_l2']['median']==5.
    assert row['raw_gradient_rows_above_clip_norm']==1
    assert row['age']==dict(minimum=1,maximum=9)
    json.dumps(row,allow_nan=False)


def test_health_rejects_unknown_coordinates_and_mismatched_state():
    args = dict(before=[[.5]],after=[[.4]],gradient=[[1.]],coordinates='unit')
    with pytest.raises(ValueError,match='coordinate'): summarize(**dict(args,coordinates=''))
    with pytest.raises(ValueError,match='age'): summarize(**args,ages=np.array([.5]))
    with pytest.raises(ValueError,match='moment'): summarize(**args,moments=dict(m=[[0.]]))
    with pytest.raises(ValueError,match='outside'): summarize(**args,bounds=[[.6],[1.]])


def test_runtime_measures_one_real_operation_and_waits_for_output():
    recorder = RuntimeProfile()
    synchronized = []
    def sync(value):
        jax.block_until_ready(value)
        synchronized.append(True)
    value = recorder.measure('first_gradient_call',lambda:jnp.square(jnp.arange(20.)),synchronize=sync)
    np.testing.assert_array_equal(value,np.square(np.arange(20.)))
    assert synchronized==[True]
    row = recorder.report()['phases'][0]
    assert row['status']=='completed' and row['elapsed_seconds']>=0
    assert row['process_cpu_seconds']>=0


def test_runtime_records_failure_and_rejects_nested_calls():
    recorder = RuntimeProfile()
    def operation():
        return recorder.measure('nested',lambda:None,synchronize=lambda x:None)
    with pytest.raises(ValueError,match='nonnested'):
        recorder.measure('outer',operation,synchronize=lambda x:None)
    assert recorder.phases[0]['status']=='failed'
    assert recorder.measure('next',lambda:3,synchronize=lambda x:None)==3


def test_gpu_sampling_binds_exact_device_and_propagates_errors(monkeypatch):
    recorder = RuntimeProfile()
    def run(command,**kwargs):
        assert '--id=GPU-exact' in command and kwargs['check'] and kwargs['timeout']==5
        return SimpleNamespace(stdout='GPU-exact, 83, 1024, 40960\n')
    monkeypatch.setattr(subprocess,'run',run)
    row = recorder.sample_gpu('GPU-exact',scored_seconds=60.)
    assert row['utilization_percent']==83 and row['memory_total_mib']==40960
    monkeypatch.setattr(subprocess,'run',lambda *a,**k:SimpleNamespace(stdout='GPU-other, 0, 0, 40960'))
    with pytest.raises(ValueError,match='identity'): recorder.sample_gpu('GPU-exact',scored_seconds=120.)
    assert len(recorder.gpu_samples)==1
    with pytest.raises(ValueError,match='UUID'): recorder.sample_gpu('0',scored_seconds=120.)


def test_offline_gade_profile_uses_only_hash_bound_measured_arrays(tmp_path):
    import hashlib
    path = tmp_path/'transition-000.npz'
    np.savez(path,before_x=[[.5]],after_x=[[.4]],gradient=[[2.]],
        before_m=[[0.]],before_v=[[0.]],before_age=np.array([0]),
        kind=np.asarray('parent'),index=np.asarray(0),flags=[True])
    report = dict(method='GADE',source={'fork_sha256':'a'*64},transitions=[dict(
        file=path.name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),scored_seconds=1.)],
        gradient_calls=1,value_batches=1,gradient_seconds=1.,value_seconds=2.)
    (tmp_path/'summary.json').write_text(json.dumps(report))
    result = profile(tmp_path)
    assert result['objective_calls_added']==0 and result['samples'][0]['kind']=='parent'
    assert result['samples'][0]['actual_step_l2']['median']==pytest.approx(.1)
    with path.open('ab') as stream: stream.write(b'tampered')
    with pytest.raises(ValueError,match='hash'): profile(tmp_path)

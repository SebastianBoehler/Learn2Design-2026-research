"""Worker retention to validator seam, using histories rather than science calls."""
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace
import zipfile

import pytest

from lab.campaigns.durable_json import write_json_durable as save
from lab.experiment_scoring import endpoint, objective_trace
from lab.native_refine_overnight import worker, validation, driver
from lab.tests.test_native_refine_validation import retained

ROOT = Path(__file__).resolve().parents[2]


def lifecycle(retained):
    root, path, output = retained
    result = validation.read(output / 'result.json')
    assignment = result['assignment']
    trace = validation.read(output / 'trace.json')['trace']
    public = SimpleNamespace(budget_exceeded=False, time_elapsed=assignment['stop_seconds']+2,
        max_time=14400, eval_count=0, time_steps=[], loss_history=[], is_feasible_history=[],
        start_logging=lambda: None)
    scoring = SimpleNamespace(objective_trace=objective_trace, endpoint=endpoint)
    observed = worker.ObservedObjective(public, assignment, result['source_sha256'], output,
                                       save, scoring, result['runtime_sha256'])
    observed.start_logging()
    public.time_steps = [r['seconds'] for r in trace]
    public.loss_history = [r['losses'] for r in trace]
    # objective_trace takes real numerical arrays; derivative placeholders are NaN.
    public.loss_history[0] = [float('nan')]
    public.is_feasible_history = [None] + [r['feasible'] for r in trace[1:]]
    public.eval_count = 3
    policy = result['policy']
    inner = SimpleNamespace(correction_age=SimpleNamespace(global_step=1),
                            phase_log=policy['phase_log'])
    if policy['refinement'] is not None:
        inner.refinement_evidence = policy['refinement']
    algorithm = SimpleNamespace(algorithm=SimpleNamespace(inner=inner,
        module=SimpleNamespace(source_fork=policy['algorithm_fork'])))
    return result, observed, algorithm


def test_shared_worker_retention_validates_both_methods_and_horizons(retained):
    root, path, output = retained
    result, observed, algorithm = lifecycle(retained)
    worker.check_context(result['identity'], result['assignment'])
    assert observed.max_time == 14400 and observed.budget_exceeded
    failure = worker.retain(output, result, observed, algorithm, validation, save,
                            time.monotonic()-result['assignment']['stop_seconds']-20)
    assert failure is None
    receipt = validation.validate(root, path)
    assert receipt['endpoint']['score'] == .2
    assert receipt['endpoint']['excluded_late_samples'] == 1
    assert receipt['method'] == result['assignment']['method']
    signature = driver.gate(receipt, result['source_sha256'], receipt['job_id'], result['assignment'])
    assert signature == receipt['runtime_compatibility_sha256']


def test_termination_retains_partial_evidence_and_never_qualifies(retained):
    root, path, output = retained
    result, observed, algorithm = lifecycle(retained)
    result['execution'] = dict(status='failed', error='pure fixture termination')
    with pytest.raises(worker.Terminated):
        worker.interrupted(15, None)
    assert worker.retain(output, result, observed, algorithm, validation, save,
                         time.monotonic()-20) is None
    assert validation.read(output / 'trace.json')['trace']
    with pytest.raises(ValueError, match='complete'):
        validation.validate(root, path)


def test_source_verification_and_worker_import_do_not_preload_lab(retained):
    root, path, _ = retained
    script = '''
import importlib.util,pathlib,sys
root=pathlib.Path(sys.argv[1]);assignment=pathlib.Path(sys.argv[2])
def load(name,path):
 spec=importlib.util.spec_from_file_location(name,path)
 module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
worker=load('worker',root/'repo/lab/native_refine_overnight/worker.py')
validator=load('validation',root/'repo/lab/native_refine_overnight/validation.py')
validator.frozen(root,assignment)
assert not any(n=='lab' or n.startswith('lab.') for n in sys.modules)
print('zero-science standalone source verification passed')
'''
    run = subprocess.run([sys.executable, '-I', '-B', '-c', script, str(root), str(path)],
                         capture_output=True, text=True, check=True, timeout=30)
    assert run.stdout.strip() == 'zero-science standalone source verification passed'


@pytest.mark.parametrize('key', ['base_hash', 'topology_seed', 'optimizer_seed'])
def test_wrong_public_identity_fails_before_scoring(retained, key):
    _, _, output = retained
    result = validation.read(output / 'result.json')
    public = dict(result['identity'])
    public[key] = 'different' if key == 'base_hash' else public[key]+1
    with pytest.raises(ValueError, match='before scoring'):
        worker.check_context(public, result['assignment'])


@pytest.mark.parametrize('member', ['../escape', '/absolute'])
def test_extract_rejects_unsafe_members(tmp_path, member):
    package = tmp_path / 'unsafe.zip'
    with zipfile.ZipFile(package, 'w') as archive:
        archive.writestr(member, 'unsafe')
    directory = tmp_path / 'extracted'
    directory.mkdir()
    with pytest.raises(ValueError, match='unsafe'):
        worker.extract(package, directory)


def test_failed_retention_keeps_result_and_partial_inventory(retained):
    _, _, output = retained
    result, observed, algorithm = lifecycle(retained)
    observed._objective.is_feasible_history = []
    error = worker.retain(output, result, observed, algorithm, validation, save, time.monotonic())
    assert isinstance(error, ValueError)
    raw = validation.read(output / 'result.json')
    assert raw['execution']['status'] == 'failed' and 'retention_error' in raw
    assert validation.read(output / 'evidence.json')['files']

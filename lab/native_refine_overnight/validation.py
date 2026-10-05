"""Retained lifecycle and raw-endpoint validation for independent N/NR lanes."""
import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import zipfile


def load_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(Path(path).read_text())


def frozen(root, assignment_path):
    root, assignment_path = Path(root).resolve(), Path(assignment_path).resolve()
    deployment = load_file('native_refine_deployment',
        root / 'repo/lab/native_refine_overnight/deployment.py')
    manifest = deployment.verify_source(root)
    name = assignment_path.relative_to(root).as_posix()
    if name not in manifest['files']:
        raise ValueError('assignment is not frozen')
    assignment = read(assignment_path)
    if assignment['method'] not in ('N', 'NR'):
        raise ValueError('unknown native/refinement method')
    stop = assignment['stop_seconds']
    if (assignment['budget_seconds'] != 14400 or stop not in (600, 14400)
            or assignment['participant_runtime_cap_seconds'] != (1200 if stop == 600 else 16200)):
        raise ValueError('registered horizon or participant cap differs')
    arm = assignment['arm']
    expected = f"{'mechanics' if stop == 600 else assignment['case']}-{assignment['method']}"
    if Path(arm).name != arm or arm in ('.', '..') or arm != expected:
        raise ValueError('arm identity differs')
    if assignment != read(root / 'plan.json')['assignments'][arm]:
        raise ValueError('assignment differs from frozen plan')
    package = root / 'packages' / (assignment['method'] + '.zip')
    if sha(package) != assignment['package_sha256']:
        raise ValueError('exact package differs')
    return assignment, manifest['source_sha256']


def policy_check(root, assignment, policy):
    with zipfile.ZipFile(root / 'packages' / (assignment['method'] + '.zip')) as archive:
        identity = json.loads(archive.read('SCIENTIFIC_IDENTITY.json'))
        phases = {}
        exec(compile(archive.read('lab/public_reference/phases.py'),
                     'package:phases.py', 'exec'), phases)
    fork = policy['algorithm_fork']
    if (identity['method'] != assignment['method']
            or fork['fork_sha256'] != identity['algorithm_fork_sha256']
            or fork['correction_age_enabled'] is not False):
        raise ValueError('executed native algorithm fork differs')
    failures = phases['mechanism_failures'](policy['phase_log'])
    if policy['main_steps'] < 1 or policy['failures'] != failures or failures:
        raise ValueError('declared main mechanism did not execute successfully')
    refinement = policy['refinement']
    if assignment['method'] == 'NR':
        expected = dict(method='R', steps=24, candidates=64, evaluated_points=1536)
        if (refinement is None or any(refinement[key] != value for key, value in expected.items())
                or not math.isfinite(refinement['seconds']) or refinement['seconds'] < 0):
            raise ValueError('NR refinement incomplete or differs')
    elif refinement is not None:
        raise ValueError('unexpected refinement in N control')


def validate(root, assignment_path, output=None):
    root = Path(root).resolve()
    assignment, source = frozen(root, assignment_path)
    expected_output = root / 'results' / assignment['arm']
    output = expected_output if output is None else Path(output).resolve()
    if output != expected_output:
        raise ValueError('result output path differs')
    evidence = read(output / 'evidence.json')
    inventory = {'result.json', 'runtime.json', 'scored-start.json', 'trace.json'}
    if set(evidence['files']) != inventory:
        raise ValueError('retained evidence inventory differs')
    for name, expected in evidence['files'].items():
        if sha(output / name) != expected:
            raise ValueError('retained raw hash differs: ' + name)
    result, runtime = read(output / 'result.json'), read(output / 'runtime.json')
    marker, trace = read(output / 'scored-start.json'), read(output / 'trace.json')
    if result['assignment'] != assignment or result['source_sha256'] != source:
        raise ValueError('result assignment or source differs')
    if result['execution']['status'] != 'returned' or 'retention_error' in result:
        raise ValueError('participant did not complete successfully')
    if result['identity']['base_hash'] != assignment['base_hash']:
        raise ValueError('physical base differs')
    for key in ('topology_seed', 'optimizer_seed'):
        if result['identity'][key] != assignment[key]:
            raise ValueError('seed identity differs')
    runtime_sha = sha(output / 'runtime.json')
    if (marker['entry_eval_count'] != 0 or marker['source_sha256'] != source
            or marker['package_sha256'] != assignment['package_sha256']
            or marker['assignment'] != assignment or marker['runtime_sha256'] != runtime_sha
            or marker['budget_seconds'] != 14400):
        raise ValueError('scored lifecycle marker differs')
    runtime_checks = load_file('native_refine_runtime', root / 'repo/lab/round3_campaign/runtime.py')
    runtime_checks.check(runtime, read(root / 'runtime-policy.json'))
    clocks = [result[key] for key in ('returned_at_scored_seconds', 'scored_seconds', 'wall_seconds')]
    if (not all(math.isfinite(value) for value in clocks) or result['runtime_sha256'] != runtime_sha
            or clocks[0] < assignment['stop_seconds'] or clocks[1] < clocks[0]
            or not 0 < clocks[2] <= assignment['participant_runtime_cap_seconds']):
        raise ValueError('runtime receipt or complete horizon differs')
    policy_check(root, assignment, result['policy'])
    scoring = load_file('native_refine_scoring', root / 'repo/lab/experiment_scoring.py')
    endpoint = scoring.endpoint(trace['trace'], budget_seconds=assignment['stop_seconds'])
    if endpoint != result['endpoint']:
        raise ValueError('retained endpoint reconstruction differs')
    if endpoint['status'] != 'feasible' or not math.isfinite(endpoint['score']):
        raise ValueError('campaign endpoint unresolved or lacks finite feasible evidence')
    return dict(status='validated', arm=assignment['arm'], method=assignment['method'],
        source_sha256=source, zip_sha256=assignment['package_sha256'], endpoint=endpoint,
        **{key: runtime[key] for key in ('job_id', 'step_id', 'gpu_uuid', 'cpu_count',
            'memory_limit_bytes', 'cpu_affinity', 'memory_limit_cgroups', 'runtime_compatibility_sha256')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--assignment', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(args.root, args.assignment, args.output), allow_nan=False))

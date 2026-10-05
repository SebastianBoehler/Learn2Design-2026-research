"""Pure retained-evidence gate for the fixed Round 3 package campaign."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import math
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
    manifest = read(root / 'source-manifest.json')
    files = manifest['files']
    source = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    if source != manifest['source_sha256']:
        raise ValueError('source manifest identity differs')
    for name, expected in files.items():
        path = (root / name).resolve()
        if not path.is_relative_to(root) or sha(path) != expected:
            raise ValueError('frozen source member differs: ' + name)
    if str(assignment_path.relative_to(root)) not in files:
        raise ValueError('assignment is not frozen')
    assignment = read(assignment_path)
    if assignment['method'] not in ('S', 'N', 'R'):
        raise ValueError('unknown fixed method')
    if (assignment['budget_seconds'] != 14400
            or assignment['stop_seconds'] not in (600, 14400)
            or assignment['participant_runtime_cap_seconds'] != (
                1500 if assignment['stop_seconds'] == 600 else 16200)):
        raise ValueError('registered policy horizon or participant cap differs')
    arm = assignment['arm']
    if (Path(arm).name != arm or arm in ('.', '..')
            or arm != f"{'mechanics' if assignment['stop_seconds'] == 600 else assignment['case']}-{assignment['method']}"):
        raise ValueError('arm identity differs')
    package = root / 'packages' / f"{assignment['method']}.zip"
    if (str(package.relative_to(root)) not in files
            or sha(package) != assignment['package_sha256']):
        raise ValueError('exact package differs')
    return assignment, source


def validate(root, assignment_path, output):
    root, output = Path(root).resolve(), Path(output).resolve()
    assignment, source = frozen(root, assignment_path)
    if output != root / 'results' / assignment['arm']:
        raise ValueError('result output path differs')
    evidence = read(output / 'evidence.json')
    expected = {'result.json', 'runtime.json', 'scored-start.json', 'trace.json'}
    if set(evidence['files']) != expected:
        raise ValueError('retained evidence inventory differs')
    for name, expected_hash in evidence['files'].items():
        if sha(output / name) != expected_hash:
            raise ValueError('retained raw hash differs: ' + name)
    result, runtime = read(output / 'result.json'), read(output / 'runtime.json')
    marker, trace = read(output / 'scored-start.json'), read(output / 'trace.json')
    if result['assignment'] != assignment or result['source_sha256'] != source:
        raise ValueError('result assignment or source differs')
    if result['execution']['status'] != 'returned':
        raise ValueError('participant did not complete successfully')
    if result['identity']['base_hash'] != assignment['base_hash']:
        raise ValueError('physical base differs')
    for key in ('topology_seed', 'optimizer_seed'):
        if result['identity'][key] != assignment[key]:
            raise ValueError('seed identity differs')
    if (marker['entry_eval_count'] != 0 or marker['source_sha256'] != source
            or marker['package_sha256'] != assignment['package_sha256']
            or marker['assignment'] != assignment
            or marker['runtime_sha256'] != sha(output / 'runtime.json')
            or marker['budget_seconds'] != 14400):
        raise ValueError('scored lifecycle marker differs')
    runtime_checks = load_file('round3_runtime', root / 'repo/lab/round3_campaign/runtime.py')
    runtime_checks.check(runtime, read(root / 'runtime-policy.json'))
    if (result['runtime_sha256'] != sha(output / 'runtime.json')
            or result['returned_at_scored_seconds'] < assignment['stop_seconds']
            or result['wall_seconds'] > assignment['participant_runtime_cap_seconds']):
        raise ValueError('runtime receipt or complete horizon differs')
    policy = result['policy']
    with zipfile.ZipFile(root / 'packages' / f"{assignment['method']}.zip") as archive:
        package_identity = json.loads(archive.read('SCIENTIFIC_IDENTITY.json'))
    if policy['algorithm_fork']['fork_sha256'] != package_identity['algorithm_fork_sha256']:
        raise ValueError('executed algorithm fork differs')
    if policy['main_steps'] < 1 or policy['failures']:
        raise ValueError('declared main policy was not executed')
    if assignment['method'] == 'R':
        refinement = policy['refinement']
        if any(refinement[key] != value for key, value in {
                'method': 'R', 'steps': 24, 'candidates': 64,
                'evaluated_points': 1536}.items()):
            raise ValueError('R refinement incomplete or differs')
    elif policy['refinement'] is not None:
        raise ValueError('unexpected refinement in S or N')
    scoring = load_file('round3_scoring', root / 'repo/lab/experiment_scoring.py')
    endpoint = scoring.endpoint(trace['trace'], budget_seconds=assignment['stop_seconds'])
    if endpoint != result['endpoint']:
        raise ValueError('retained endpoint reconstruction differs')
    # This qualification gate belongs to this finite campaign, not API eligibility.
    if endpoint['status'] != 'feasible' or not math.isfinite(endpoint['score']):
        raise ValueError('campaign endpoint is unresolved or lacks finite feasible evidence')
    return dict(status='validated', arm=assignment['arm'], method=assignment['method'],
                source_sha256=source, zip_sha256=assignment['package_sha256'],
                endpoint=endpoint, **{key: runtime[key] for key in
                    ('job_id', 'step_id', 'gpu_uuid', 'cpu_count', 'memory_limit_bytes',
                     'cpu_affinity', 'memory_limit_cgroups', 'runtime_compatibility_sha256')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--assignment', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(validate(args.root, args.assignment, args.output), allow_nan=False))

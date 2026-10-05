"""Frozen input, runtime and Objective-admitted endpoint validation for each lane."""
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


def read(path):
    return json.loads(Path(path).read_text())


def sha(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def verify_source(root):
    root = Path(root).resolve(strict=True)
    manifest = read(root / 'source-manifest.json')
    identity = hashlib.sha256(json.dumps(manifest['files'], sort_keys=True).encode()).hexdigest()
    if identity != manifest['source_sha256']:
        raise ValueError('source manifest identity differs')
    required = {'plan.json','runtime-policy.json','repo/lab/experiment_context.py',
                'repo/lab/experiment_scoring.py','repo/lab/round3_campaign/runtime.py',
                'repo/lab/campaigns/durable_json.py'}
    required.update(f'repo/lab/final_round_campaign/{name}.py'
                    for name in ('worker','validation','observed','driver','deployment'))
    if not required <= manifest['files'].keys():
        raise ValueError('source manifest lacks complete campaign execution closure')
    for name, expected in manifest['files'].items():
        path = root / name
        if (Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink()
                or not path.resolve().is_relative_to(root) or sha(path) != expected):
            raise ValueError('frozen source differs: ' + name)
    return manifest


def frozen(root, assignment_path):
    root, path = Path(root).resolve(strict=True), Path(assignment_path).resolve(strict=True)
    manifest = verify_source(root)
    if path.relative_to(root).as_posix() not in manifest['files']:
        raise ValueError('assignment is not frozen')
    row = read(path)
    arm = row['arm']
    if (Path(arm).name != arm or arm in ('.', '..')
            or row != read(root / 'plan.json')['assignments'][arm]
            or path != root / f'assignments/{arm}.json'):
        raise ValueError('assignment differs from registered plan')
    package = root / f"packages/{row['method']}.zip"
    if (f"packages/{row['method']}.zip" not in manifest['files']
            or sha(package) != row['package_sha256']):
        raise ValueError('exact participant package differs')
    stop = row['stop_seconds']
    if (type(row['qualification']) is not bool or row['budget_seconds'] != 14400
            or not math.isfinite(stop) or stop <= 0
            or (stop > 600 if row['qualification'] else stop != 14400)
            or type(row['participant_runtime_cap_seconds']) is not int
            or type(row['validation_runtime_cap_seconds']) is not int
            or row['participant_runtime_cap_seconds'] <= 0
            or row['validation_runtime_cap_seconds'] <= 0):
        raise ValueError('registered horizon or stage caps differ')
    return row, manifest['source_sha256']


def check_environment(root, runtime):
    expected = read(Path(root) / 'runtime-policy.json')['execution_environment']
    if runtime['execution_environment'] != expected:
        raise ValueError('execution environment differs from measured frozen policy')


def file_inventory(output):
    files = {}
    for path in sorted(Path(output).rglob('*')):
        name = path.relative_to(output).as_posix()
        if path.is_symlink():
            raise ValueError('retained evidence contains a symlink')
        if path.is_file() and (path.name in ('result.json','runtime.json','scored-start.json','trace.json')
                               or name.startswith('method-state/')):
            files[name] = sha(path)
    return files


def validate(root, assignment_path, output=None):
    root = Path(root).resolve(strict=True)
    assignment, source = frozen(root, assignment_path)
    expected = root / 'results' / assignment['arm']
    output = expected if output is None else Path(output).resolve(strict=True)
    if output != expected:
        raise ValueError('result output path differs')
    evidence = read(output / 'evidence.json')
    required = {'result.json','runtime.json','scored-start.json','trace.json'}
    if not required <= evidence['files'].keys() or evidence['files'] != file_inventory(output):
        raise ValueError('retained evidence inventory or hashes differ')
    result, runtime, marker = (read(output / name) for name in
                              ('result.json','runtime.json','scored-start.json'))
    if result['assignment'] != assignment or result['source_sha256'] != source:
        raise ValueError('result assignment or source differs')
    with zipfile.ZipFile(root/f"packages/{assignment['method']}.zip") as package:
        identity = json.loads(package.read('SCIENTIFIC_IDENTITY.json'))
    if (result['scientific_identity'] != identity or identity['method'] != assignment['method']
            or result['execution_fork']['fork_sha256'] != identity['algorithm_fork_sha256']):
        raise ValueError('retained executed fork differs from exact package')
    if (result['execution']['status'] != 'returned' or 'retention_error' in result
            or 'method_evidence_error' in result):
        raise ValueError('participant or evidence retention did not complete')
    if any(result['identity'][key] != assignment[key]
           for key in ('base_hash','topology_seed','optimizer_seed')):
        raise ValueError('public base or seeds differ')
    runtime_sha = sha(output / 'runtime.json')
    if (marker['entry_eval_count'] != 0 or marker['source_sha256'] != source
            or marker['package_sha256'] != assignment['package_sha256']
            or marker['assignment'] != assignment or marker['runtime_sha256'] != runtime_sha
            or marker['budget_seconds'] != 14400 or result['runtime_sha256'] != runtime_sha):
        raise ValueError('scored lifecycle marker differs')
    policy = read(root / 'runtime-policy.json')
    checks = load_file('final_round_runtime', root / 'repo/lab/round3_campaign/runtime.py')
    checks.check(runtime, policy)
    check_environment(root, runtime)
    if (not math.isfinite(result['wall_seconds']) or not
            0 < result['wall_seconds'] <= assignment['participant_runtime_cap_seconds']):
        raise ValueError('participant wall cap differs')
    clocks = [result[key] for key in ('returned_at_scored_seconds','scored_seconds')]
    if (not all(math.isfinite(value) for value in clocks)
            or clocks[0] < assignment['stop_seconds'] or clocks[1] < clocks[0]):
        raise ValueError('registered complete scored horizon did not execute')
    if assignment['qualification'] and assignment['method'] != 'N':
        mechanism = result.get('method_evidence', {})
        if (mechanism.get('method') != assignment['method']
                or mechanism.get('qualification') is not True
                or mechanism.get('mechanism_executed') is not True):
            raise ValueError('qualification did not exercise declared mechanism')
    elif result.get('method_evidence', {}).get('qualification', False):
        raise ValueError('qualification-only policy appeared in science')
    scoring = load_file('final_round_scoring', root / 'repo/lab/experiment_scoring.py')
    endpoint = scoring.endpoint(read(output / 'trace.json')['trace'],
                               budget_seconds=assignment['stop_seconds'])
    if endpoint != result['endpoint']:
        raise ValueError('retained endpoint reconstruction differs')
    if assignment['qualification'] and endpoint['status'] != 'feasible':
        raise ValueError('qualification lacks finite feasible evidence')
    return dict(status='validated', arm=assignment['arm'], method=assignment['method'],
        source_sha256=source, zip_sha256=assignment['package_sha256'], endpoint=endpoint,
        qualification=assignment['qualification'], evidence_sha256=sha(output/'evidence.json'),
        **{key:runtime[key] for key in ('job_id','step_id','gpu_uuid','cpu_count',
           'memory_limit_bytes','cpu_affinity','memory_limit_cgroups','runtime_compatibility_sha256')})


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--assignment', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(args.root, args.assignment, args.output), allow_nan=False))

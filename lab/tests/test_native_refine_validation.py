"""Pure retained fixtures: independent N/NR source, lifecycle and endpoint gates."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

from lab.campaigns.durable_json import write_json_durable as save
from lab.experiment_scoring import endpoint
from lab.native_refine_overnight import validation
from lab.tests.test_round3_worker import valid_runtime, runtime_policy

ROOT = Path(__file__).resolve().parents[2]
RAW_NAMES = ('result.json', 'runtime.json', 'scored-start.json', 'trace.json')


def rehash(output):
    save(output / 'evidence.json', {'files': {name: validation.sha(output / name) for name in RAW_NAMES}})


def freeze(root):
    files = {p.relative_to(root).as_posix(): validation.sha(p)
             for p in root.rglob('*') if p.is_file() and 'results' not in p.relative_to(root).parts
             and p.name != 'source-manifest.json'}
    source = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
    save(root / 'source-manifest.json', dict(files=files, source_sha256=source))
    return source


@pytest.fixture(params=[('N', 600), ('NR', 600), ('N', 14400), ('NR', 14400)])
def retained(tmp_path, request):
    method, stop = request.param
    root = tmp_path
    files = ['lab/campaigns/durable_json.py', 'lab/campaigns/durable_artifacts.py',
             'lab/round3_campaign/runtime.py', 'lab/experiment_scoring.py']
    files += ['lab/native_refine_overnight/' + name + '.py' for name in
              ('driver', 'worker', 'validation', 'deployment', 'dispatch', 'analysis')]
    for name in files:
        target = root / 'repo' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        source = ROOT / name
        target.write_bytes(source.read_bytes() if source.exists() else b'# Unexecuted fixture-only source member.\n')
    assignments = {}
    for candidate in ('N', 'NR'):
        package = root / 'packages' / (candidate + '.zip')
        package.parent.mkdir(exist_ok=True)
        with zipfile.ZipFile(package, 'w') as archive:
            archive.writestr('SCIENTIFIC_IDENTITY.json', json.dumps(dict(
                method=candidate, algorithm_fork_sha256='f' * 64)))
            archive.writestr('lab/public_reference/phases.py',
                (ROOT / 'lab/public_reference/phases.py').read_bytes())
        for stage in ('mechanics', 'O1', 'O2', 'O3'):
            limit = 600 if stage == 'mechanics' else 14400
            arm = stage + '-' + candidate
            row = dict(arm=arm, case='O1' if stage == 'mechanics' else stage,
                method=candidate, topology_seed=123, optimizer_seed=456,
                base_hash='base', budget_seconds=14400, stop_seconds=limit,
                participant_runtime_cap_seconds=1200 if limit == 600 else 16200,
                package_sha256=validation.sha(package))
            assignments[arm] = row
            save(root / 'assignments' / (arm + '.json'), row)
    save(root / 'plan.json', dict(assignments=assignments))
    save(root / 'runtime-policy.json', runtime_policy())
    source = freeze(root)
    arm = ('mechanics' if stop == 600 else 'O1') + '-' + method
    path, assignment = root / 'assignments' / (arm + '.json'), assignments[arm]
    output = root / 'results' / arm
    save(output / 'runtime.json', valid_runtime())
    runtime_sha = validation.sha(output / 'runtime.json')
    save(output / 'scored-start.json', dict(entry_eval_count=0, source_sha256=source,
        package_sha256=assignment['package_sha256'], assignment=assignment,
        runtime_sha256=runtime_sha, budget_seconds=14400))
    trace = [dict(seconds=0, losses=[None], feasible=[None]),
             dict(seconds=stop-10, losses=[.2, -.3], feasible=[True, False]),
             dict(seconds=stop+1, losses=[-.5], feasible=[True])]
    save(output / 'trace.json', dict(trace=trace))
    refinement = None if method == 'N' else dict(method='R', steps=24, candidates=64,
                                               evaluated_points=1536, seconds=80)
    result = dict(assignment=assignment, source_sha256=source, execution={'status': 'returned'},
        identity=dict(base_hash='base', topology_seed=123, optimizer_seed=456),
        runtime_sha256=runtime_sha, scored_seconds=stop+2,
        returned_at_scored_seconds=stop+1, wall_seconds=stop+20,
        policy=dict(main_steps=1, failures=[], phase_log=['screen completed'],
            algorithm_fork=dict(fork_sha256='f' * 64, correction_age_enabled=False),
            refinement=refinement), endpoint=endpoint(trace, budget_seconds=stop))
    save(output / 'result.json', result)
    rehash(output)
    return root, path, output


def test_validator_reconstructs_own_timely_feasible_minimum(retained):
    receipt = validation.validate(*retained)
    assert receipt['status'] == 'validated'
    assert receipt['endpoint']['score'] == .2
    assert receipt['endpoint']['excluded_late_samples'] == 1
    assert receipt['endpoint']['derivative_placeholders'] == 1
    assert receipt == validation.validate(retained[0], retained[1])


@pytest.mark.parametrize('change,match', [
    (lambda r: r.update(returned_at_scored_seconds=r['assignment']['stop_seconds']-1), 'horizon'),
    (lambda r: r['identity'].update(base_hash='wrong'), 'base'),
    (lambda r: r['identity'].update(optimizer_seed=999), 'seed'),
    (lambda r: r['identity'].update(topology_seed=999), 'seed'),
    (lambda r: r['policy']['algorithm_fork'].update(correction_age_enabled=True), 'fork'),
    (lambda r: r['policy'].update(phase_log=['main phase failed'], failures=[]), 'mechanism'),
    (lambda r: r.update(execution={'status': 'failed'}), 'complete'),
    (lambda r: r['endpoint'].update(score=-.5), 'reconstruction'),
    (lambda r: r.update(runtime_sha256='different'), 'runtime'),
])
def test_invalid_result_is_rejected_even_after_raw_rehash(retained, change, match):
    root, path, output = retained
    result = validation.read(output / 'result.json')
    change(result)
    save(output / 'result.json', result)
    rehash(output)
    with pytest.raises(ValueError, match=match):
        validation.validate(root, path)


def test_refinement_is_method_specific(retained):
    root, path, output = retained
    result = validation.read(output / 'result.json')
    if result['assignment']['method'] == 'NR':
        result['policy']['refinement']['evaluated_points'] = 1472
    else:
        result['policy']['refinement'] = dict(method='R', steps=24, candidates=64,
                                            evaluated_points=1536, seconds=80)
    save(output / 'result.json', result)
    rehash(output)
    with pytest.raises(ValueError, match='refinement'):
        validation.validate(root, path)


def test_assignment_registry_and_source_tampering_fail_closed(retained):
    root, path, output = retained
    assignment = validation.read(path)
    assignment['optimizer_seed'] += 1
    save(path, assignment)
    with pytest.raises(ValueError, match='frozen source'):
        validation.validate(root, path)
    freeze(root)
    with pytest.raises(ValueError, match='assignment differs'):
        validation.validate(root, path)
    assert (output / 'trace.json').exists()


def test_marker_and_raw_integrity(retained):
    root, path, output = retained
    marker = validation.read(output / 'scored-start.json')
    marker['entry_eval_count'] = 1
    save(output / 'scored-start.json', marker)
    with pytest.raises(ValueError, match='raw hash'):
        validation.validate(root, path)
    rehash(output)
    with pytest.raises(ValueError, match='lifecycle'):
        validation.validate(root, path)


def test_cli_returns_only_json(retained):
    root, path, output = retained
    run = subprocess.run([sys.executable, '-I', '-B',
        str(ROOT / 'lab/native_refine_overnight/validation.py'), '--root', str(root),
        '--assignment', str(path), '--output', str(output)],
        capture_output=True, text=True, check=True, timeout=30)
    assert json.loads(run.stdout) == validation.validate(root, path)

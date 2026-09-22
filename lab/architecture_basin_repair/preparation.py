"""Validate historical controls, test exact bytes, then freeze this new campaign."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.prepare import bundle
from lab.cma_population.protocol import WHEEL, WHEEL_SHA
from .protocol import ROOT, RUN
from lab.architecture_search.protocol import BASELINE_SOURCE

TESTS = (
    'fixed_replication', 'proposal_followup', 'proposal_followup_contract',
    'cma_population', 'cma_population_contract', 'night_queue', 'slurm_duration',
    'slurm_control_store', 'slurm_spec', 'slurm_controller',
    'slurm_controller_readback', 'slurm_controller_hardening', 'slurm_cli',
    'slurm_scheduler', 'mlcloud_remote_tasks', 'mlcloud_smoke',
    'resilient_remote_tasks', 'resilient_remote_tasks_unknown_failure',
)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_controls(here):
    from lab.fixed_replication.validate import validated
    prior = json.loads((here / 'prior.json').read_text())
    if prior['source'] != BASELINE_SOURCE or set(prior['cases']) != {'423', '424'}:
        raise ValueError('historical native panel differs')
    retained = ROOT / 'run_data/fixed-replication/retained-20260922/arms'
    receipts = {}
    for topology, index, job in ((423, 0, '2903320'), (424, 2, '2903323')):
        control = prior['cases'][str(topology)]
        directory = retained / str(index)
        if (Path(control['local_directory']).resolve() != directory.resolve()
                or control['source'] != BASELINE_SOURCE
                or control['job_id'] != job or control['locally_validated'] is not True):
            raise ValueError('historical native reference provenance differs')
        row = validated(directory, BASELINE_SOURCE, index)
        if row['method'] != 'N' or row['assignment']['topology_seed'] != topology:
            raise ValueError('reference is not the registered native control')
        if row['allocation']['job_id'] != job:
            raise ValueError('native allocation identity differs')
        for key in ('identity', 'algorithm_source', 'initial_screen', 'selected_starts', 'loss'):
            if row[key] != control[key]:
                raise ValueError('native reference drift: ' + key)
        for name, key in (('result.json', 'result_sha256'), ('curve.json', 'curve_sha256')):
            if digest(directory / name) != control[key]:
                raise ValueError('native reference file hash differs')
        receipts[str(topology)] = dict(index=index, job_id=job,
            source=BASELINE_SOURCE, result_sha256=control['result_sha256'],
            curve_sha256=control['curve_sha256'], loss=row['loss'])
    return receipts


def prepare():
    if (RUN / 'deployment.json').exists():
        raise FileExistsError('existing campaign; reconcile exact identity')
    here = ROOT / 'lab/architecture_basin_repair'
    controls = validate_controls(here)
    if digest(ROOT / WHEEL) != WHEEL_SHA:
        raise ValueError('dependency wheel drift')
    import numpy as np
    with np.load(here/'control-values.npz') as values:
        for topology,index in ((423,0),(424,2)):
            with np.load(ROOT/f'run_data/fixed-replication/retained-20260922/arms/{index}/initial-screen.npz') as native:
                for key in ('losses','merits'):
                    np.testing.assert_array_equal(values[f'{key}_{topology}'],native[key])
    tests = sorted((ROOT / 'lab/tests').glob('test_architecture_*.py'))
    if not tests:
        raise ValueError('architecture tests missing')
    tests += [ROOT / f'lab/tests/test_{name}.py' for name in TESTS]
    extras = [here/'control-values.npz', ROOT / WHEEL, ROOT / 'lab/correlated_proposals/runtime.json',
              ROOT / 'lab/public_reference/assets.json',
              ROOT / 'run_data/exp092/reference/rank4_compatible.py', *tests]
    for folder in ('probe_allocation', 'cma_population', 'proposal_followup', 'fixed_replication', 'architecture_search', 'architecture_repair'):
        extras.extend((ROOT / 'lab' / folder).glob('*.py'))
    extras.extend((ROOT/'lab/architecture_search').glob('*.json'))
    extras.extend((ROOT/'lab/architecture_search').glob('*.md'))
    for pattern in ('*.json','*.md','*.npz'):
        extras.extend((ROOT/'lab/architecture_repair').glob(pattern))
    # Mirror bundle's common dependency set so tests and the archive bind the same bytes.
    paths = set(extras)
    for folder in ('campaigns', 'reset_age', 'public_panel', 'public_reference'):
        paths.update((ROOT / 'lab' / folder).glob('*.py'))
    for pattern in ('*.py', '*.json', '*.md'):
        paths.update(here.glob(pattern))
    paths.update(ROOT / name for name in (
        'lab/__init__.py', 'lab/parallel_context.py', 'lab/tests/test_probe_allocation.py'))
    tested_manifest = {str(path.relative_to(ROOT)): digest(path) for path in sorted(paths)}
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=',
                             *map(str, tests)], cwd=ROOT, capture_output=True, text=True)
    evidence = dict(exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr,
                    tests=[str(path.relative_to(ROOT)) for path in tests], controls=controls)
    if result.returncode:
        RUN.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
        frozen(RUN / f'failed-local-tests-{stamp}.json', evidence)
        raise ValueError('local architecture/source/controller tests failed')
    if any(digest(ROOT / name) != sha for name, sha in tested_manifest.items()):
        raise ValueError('source changed during tests; freeze not created')
    if validate_controls(here) != controls:
        raise ValueError('historical native controls changed during preparation')
    local = bundle(here=here, run_dir=RUN, extra_paths=extras)
    manifest = json.loads((local / 'manifest.json').read_text())
    if manifest != tested_manifest or any(digest(ROOT / name) != sha for name, sha in manifest.items()):
        raise ValueError('frozen source differs from tested bytes')
    frozen(local / 'tests.json', evidence)
    return local


if __name__ == '__main__':
    print(prepare())

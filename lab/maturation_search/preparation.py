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
from .protocol import ROOT, RUN, BASELINE_SOURCE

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
    from lab.architecture_search.preparation import validate_controls as original
    return original(here)


def prepare():
    if (RUN / 'deployment.json').exists():
        raise FileExistsError('existing campaign; reconcile exact identity')
    here = ROOT / 'lab/maturation_search'
    controls = validate_controls(here)
    if digest(ROOT / WHEEL) != WHEEL_SHA:
        raise ValueError('dependency wheel drift')
    tests = sorted((ROOT / 'lab/tests').glob('test_maturation_*.py'))
    if not tests:
        raise ValueError('maturation tests missing')
    tests += sorted((ROOT / 'lab/tests').glob('test_architecture_*.py'))
    tests += sorted((ROOT / 'lab/tests').glob('test_landscape_*.py'))
    tests += [ROOT / f'lab/tests/test_{name}.py' for name in TESTS]
    extras = [ROOT / WHEEL, ROOT / 'lab/correlated_proposals/runtime.json',
              ROOT / 'lab/public_reference/assets.json',
              ROOT / 'run_data/exp092/reference/rank4_compatible.py', *tests]
    for folder in ('probe_allocation', 'cma_population', 'proposal_followup', 'fixed_replication',
                   'architecture_search', 'architecture_repair', 'architecture_basin_repair', 'landscape_search'):
        extras.extend((ROOT / 'lab' / folder).glob('*.py'))
    extras += [ROOT / 'lab/architecture_search/prior.json',
               ROOT / 'lab/landscape_search/prior.json',
               ROOT / 'lab/landscape_search/control-values.npz',
               ROOT / 'lab/architecture_repair/control-values.npz',
               ROOT / 'lab/architecture_basin_repair/control-values.npz']
    for pattern in ('*.json', '*.md', '*.npz'):
        extras.extend((ROOT / 'lab/landscape_search').glob(pattern))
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
        raise ValueError('local maturation/source/controller tests failed')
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

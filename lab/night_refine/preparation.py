"""Test and freeze the exact future campaign source and retained S controls."""
from datetime import datetime, timezone
import json
import os
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.cma_population.protocol import WHEEL
from lab.fresh_panel_h.preparation import controls_check, digest
from lab.probe_allocation.prepare import bundle
from .protocol import ROOT, HERE, RUN, authorized


def test_paths():
    names = ('night_policy', 'night_geometry', 'night_campaign', 'night_validation', 'sunday_policy', 'sunday_tangent', 'sunday_power_operator', 'sunday_campaign',
        'aux_capture', 'fresh_panel_result_persistence', 'fresh_panel_fu_infra',
        'fresh_panel', 'followup_power_redistribution', 'mixed_age',
        'slurm_control_store', 'slurm_spec', 'slurm_controller',
        'slurm_controller_readback', 'slurm_controller_hardening',
        'slurm_cli', 'slurm_scheduler', 'mlcloud_remote_tasks',
        'mlcloud_smoke', 'resilient_remote_tasks', 'resilient_remote_tasks_unknown_failure')
    return [ROOT / f'lab/tests/test_{name}.py' for name in names]


def source_paths(tests):
    paths = {ROOT / WHEEL, ROOT / 'lab/correlated_proposals/runtime.json',
        ROOT / 'lab/public_reference/assets.json',
        ROOT / 'run_data/exp092/reference/rank4_compatible.py',
        RUN / 'authorization.json', ROOT / 'lab/fresh_panel_h/controls.json',
        ROOT / 'lab/__init__.py', ROOT / 'lab/parallel_context.py',
        ROOT / 'lab/tests/test_probe_allocation.py', *tests}
    for folder in ('campaigns', 'reset_age', 'public_panel', 'public_reference',
            'cma_population', 'probe_allocation', 'followup_wave',
            'fresh_panel', 'fresh_panel_fu', 'sunday_power', 'night_refine'):
        paths.update((ROOT / 'lab' / folder).glob('*.py'))
    for folder in ('fresh_panel', 'sunday_power', 'night_refine'):
        paths.update((ROOT / 'lab' / folder).glob('*.json'))
        paths.update((ROOT / 'lab' / folder).glob('*.md'))
    paths.update((ROOT / 'lab').glob('corpus_*.py'))
    return sorted(paths)


def prepare():
    if (RUN / 'deployment.json').exists():
        raise FileExistsError('Overnight deployment already reserved')
    authorized()
    controls_check()
    tests = test_paths()
    paths = source_paths(tests)
    manifest = {str(path.relative_to(ROOT)): digest(path) for path in paths}
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=',
        *map(str, tests)], cwd=ROOT, capture_output=True, text=True,
        env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1', JAX_ENABLE_X64='1'))
    receipt = dict(exit_code=result.returncode, stdout=result.stdout, stderr=result.stderr,
        tests=[str(path.relative_to(ROOT)) for path in tests], at=datetime.now(timezone.utc).isoformat())
    if result.returncode:
        frozen(RUN / ('failed-tests-' + datetime.now(timezone.utc).strftime('%H%M%S%f') + '.json'), receipt)
        raise ValueError('Overnight prelaunch tests failed')
    if any(digest(ROOT / name) != sha for name, sha in manifest.items()):
        raise ValueError('source changed during tests')
    local = bundle(here=HERE, run_dir=RUN,
                   extra_paths=[path for path in paths if path.parent != HERE])
    if json.loads((local / 'manifest.json').read_text()) != manifest:
        raise ValueError('tested and frozen manifests differ')
    frozen(local / 'tests.json', receipt)
    return local


if __name__ == '__main__':
    print(prepare())

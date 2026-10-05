"""Freeze exact F/U source after retained-control and local test gates."""
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.cma_population.protocol import WHEEL
from lab.fresh_panel.preparation import prior_check
from lab.fresh_panel_h.preparation import controls_check as validate_old_controls
from lab.probe_allocation.prepare import bundle
from .protocol import ROOT, HERE, RUN, EXPERIMENT, assignment


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def authorized():
    row = json.loads((RUN / 'authorization.json').read_text())
    expected = dict(experiment=EXPERIMENT,
        arms=[f'{assignment(i)["method"]}:{assignment(i)["topology_seed"]}'
              for i in range(8)],
        control_campaign='FRESH-PANEL-001', science_arms=8,
        science_scored_seconds=14_400, maximum_concurrency=4,
        no_automatic_retry=True, no_requeue=True,
        codabench_submission_change=False, ssh_alias='mlcloud-galvani',
        cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal')
    if row != expected:
        raise ValueError('F/U authorization differs')
    return row


def controls_check():
    old = ROOT / 'lab/fresh_panel_h/controls.json'
    new = HERE / 'controls.json'
    if new.read_bytes() != old.read_bytes():
        raise ValueError('S control identity differs from audited H campaign')
    controls = validate_old_controls()
    if controls['bases_sha256'] != digest(ROOT / 'lab/fresh_panel/bases.json'):
        raise ValueError('public base identity differs')
    return controls


def prior_identity_check():
    if ((HERE / 'prior.json').read_bytes() !=
            (ROOT / 'lab/fresh_panel_h/prior.json').read_bytes()):
        raise ValueError('prior case audit identity differs')


def test_paths():
    names = ('fresh_panel_fu', 'fresh_panel_fu_infra', 'fresh_panel', 'followup_campaign',
             'slurm_control_store', 'slurm_spec', 'slurm_controller',
             'slurm_controller_readback', 'slurm_controller_hardening',
             'slurm_cli', 'slurm_scheduler', 'mlcloud_remote_tasks',
             'mlcloud_smoke', 'resilient_remote_tasks',
             'resilient_remote_tasks_unknown_failure')
    return [ROOT / f'lab/tests/test_{name}.py' for name in names]


def source_paths(tests):
    paths = {ROOT / WHEEL, ROOT / 'lab/correlated_proposals/runtime.json',
             ROOT / 'lab/public_reference/assets.json',
             ROOT / 'run_data/exp092/reference/rank4_compatible.py',
             ROOT / 'lab/next_search/prior.json', RUN / 'authorization.json',
             ROOT / 'lab/fresh_panel_h/controls.json',
             ROOT / 'lab/__init__.py', ROOT / 'lab/parallel_context.py',
             ROOT / 'lab/tests/test_probe_allocation.py', *tests}
    for folder in ('campaigns', 'reset_age', 'public_panel', 'public_reference',
                   'cma_population', 'probe_allocation', 'followup_wave',
                   'fresh_panel', 'fresh_panel_fu'):
        paths.update((ROOT / 'lab' / folder).glob('*.py'))
    for folder in ('fresh_panel', 'fresh_panel_fu'):
        paths.update((ROOT / 'lab' / folder).glob('*.json'))
        paths.update((ROOT / 'lab' / folder).glob('*.md'))
    paths.update((ROOT / 'lab').glob('corpus_*.py'))
    return sorted(paths)


def prepare():
    if (RUN / 'deployment.json').exists():
        raise FileExistsError('F/U deployment already reserved')
    authorized()
    prior_check()
    prior_identity_check()
    controls_check()
    tests = test_paths()
    missing = [str(path) for path in tests if not path.is_file()]
    if missing:
        raise FileNotFoundError(f'missing prelaunch tests: {missing}')
    paths = source_paths(tests)
    manifest = {str(path.relative_to(ROOT)): digest(path) for path in paths}
    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=',
        *map(str, tests)], cwd=ROOT, capture_output=True, text=True, env=env)
    receipt = dict(exit_code=result.returncode, stdout=result.stdout,
        stderr=result.stderr, tests=[str(path.relative_to(ROOT)) for path in tests],
        at=datetime.now(timezone.utc).isoformat())
    if result.returncode:
        frozen(RUN / ('failed-tests-' + datetime.now(timezone.utc).strftime('%H%M%S%f') + '.json'), receipt)
        raise ValueError('F/U prelaunch tests failed')
    if any(digest(ROOT / name) != sha for name, sha in manifest.items()):
        raise ValueError('source changed during tests')
    extras = [path for path in paths if path.parent != HERE]
    local = bundle(here=HERE, run_dir=RUN, extra_paths=extras)
    if json.loads((local / 'manifest.json').read_text()) != manifest:
        raise ValueError('tested and frozen manifests differ')
    frozen(local / 'tests.json', receipt)
    return local


if __name__ == '__main__':
    print(prepare())

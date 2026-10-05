"""Freeze corrected-validator source after exact control and local tests."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.cma_population.protocol import WHEEL
from lab.fresh_panel.preparation import prior_check
from lab.fresh_panel.validate import validated
from lab.probe_allocation.prepare import bundle
from .protocol import ROOT, HERE, RUN, EXPERIMENT, INDICES, assignment

ORIGINAL = ROOT / 'run_data/fresh-panel'
OLD_BUNDLE = ORIGINAL / 'prepared-3af0ffbd50c7/manifest.json'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def authorized():
    row = json.loads((RUN / 'authorization.json').read_text())
    expected = dict(experiment=EXPERIMENT,
        arms=[f'H:{assignment(i)["topology_seed"]}' for i in INDICES],
        control_campaign='FRESH-PANEL-001', science_arms=4,
        science_scored_seconds=14400, maximum_concurrency=4,
        no_automatic_retry=True, no_requeue=True,
        codabench_submission_change=False, ssh_alias='mlcloud-galvani',
        cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal')
    if row != expected:
        raise ValueError('H follow-up authorization differs')
    return row


def controls_check():
    frozen_controls = json.loads((HERE / 'controls.json').read_text())
    if (digest(ORIGINAL / 'failure-retention-20260926.json') !=
            frozen_controls['failure_retention_sha256'] or
            digest(ROOT / 'lab/fresh_panel/bases.json') != frozen_controls['bases_sha256']):
        raise ValueError('retained control receipt or bases differ')
    receipt = json.loads((ORIGINAL / 'failure-retention-20260926.json').read_text())
    if receipt['source'] != frozen_controls['original_source']:
        raise ValueError('control source differs')
    for index in INDICES:
        control = index - 1
        row = frozen_controls['controls'][str(control)]
        target = ORIGINAL / 'failed-raw-20260926/arms' / str(control)
        if (digest(target / 'result.json') != row['result_sha256'] or
                receipt['controls'][str(control)]['job_id'] != row['job_id'] or
                receipt['controls'][str(control)]['result_sha256'] != row['result_sha256'] or
                receipt['terminal'][row['job_id']]['state'] != 'FAILED' or
                validated(target, frozen_controls['original_source'], control,
                          receipt=False)['loss'] != row['loss']):
            raise ValueError(f'control {control} is not source-bound complete')
    return frozen_controls


def source_check():
    original = json.loads(OLD_BUNDLE.read_text())
    changed = {name for name, sha in original.items()
               if not (ROOT / name).is_file() or digest(ROOT / name) != sha}
    if changed != {'lab/fresh_panel/validate.py', 'lab/tests/test_fresh_panel.py'}:
        raise ValueError(f'unexpected original source drift: {sorted(changed)}')


def prepare():
    if (RUN / 'deployment.json').exists():
        raise FileExistsError('H follow-up deployment already reserved')
    authorized()
    prior_check()
    controls_check()
    source_check()
    tests = [ROOT / 'lab/tests/test_fresh_panel_h.py',
             ROOT / 'lab/tests/test_fresh_panel.py',
             ROOT / 'lab/tests/test_followup_campaign.py']
    tests += [ROOT / f'lab/tests/test_{name}.py' for name in
              ('slurm_control_store', 'slurm_spec', 'slurm_controller',
               'slurm_controller_readback', 'slurm_controller_hardening',
               'slurm_cli', 'slurm_scheduler', 'mlcloud_remote_tasks',
               'mlcloud_smoke', 'resilient_remote_tasks',
               'resilient_remote_tasks_unknown_failure')]
    extras = [ROOT / WHEEL, ROOT / 'lab/correlated_proposals/runtime.json',
              ROOT / 'lab/public_reference/assets.json',
              ROOT / 'run_data/exp092/reference/rank4_compatible.py',
              ROOT / 'lab/next_search/prior.json', RUN / 'authorization.json', *tests]
    for folder in ('cma_population', 'probe_allocation', 'followup_wave',
                   'fresh_panel'):
        extras += list((ROOT / 'lab' / folder).glob('*.py'))
    extras += list((ROOT / 'lab/fresh_panel').glob('*.json'))
    extras += list((ROOT / 'lab/fresh_panel').glob('*.md'))
    extras += list((ROOT / 'lab').glob('corpus_*.py'))
    paths = set(extras)
    for folder in ('campaigns', 'reset_age', 'public_panel', 'public_reference'):
        paths.update((ROOT / 'lab' / folder).glob('*.py'))
    for folder in ('fresh_panel', 'fresh_panel_h'):
        paths.update((ROOT / 'lab' / folder).glob('*.json'))
        paths.update((ROOT / 'lab' / folder).glob('*.md'))
    paths.update(HERE.glob('*.py'))
    paths.update([ROOT / 'lab/__init__.py', ROOT / 'lab/parallel_context.py',
                  ROOT / 'lab/tests/test_probe_allocation.py'])
    manifest = {str(path.relative_to(ROOT)): digest(path) for path in sorted(paths)}
    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=',
        *map(str, tests)], cwd=ROOT, capture_output=True, text=True, env=env)
    receipt = dict(exit_code=result.returncode, stdout=result.stdout,
        stderr=result.stderr, tests=[str(path.relative_to(ROOT)) for path in tests],
        at=datetime.now(timezone.utc).isoformat())
    if result.returncode:
        frozen(RUN / ('failed-tests-' + datetime.now(timezone.utc).strftime('%H%M%S%f') + '.json'), receipt)
        raise ValueError('H follow-up prelaunch tests failed')
    if any(digest(ROOT / name) != sha for name, sha in manifest.items()):
        raise ValueError('source changed during tests')
    local = bundle(here=HERE, run_dir=RUN, extra_paths=extras)
    if json.loads((local / 'manifest.json').read_text()) != manifest:
        raise ValueError('tested and frozen manifests differ')
    frozen(local / 'tests.json', receipt)
    return local


if __name__ == '__main__':
    print(prepare())

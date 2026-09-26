"""Validate approved source and controls, then freeze a source-only archive."""
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.cma_population.protocol import WHEEL, WHEEL_SHA
from lab.probe_allocation.prepare import bundle
from .protocol import ROOT, HERE, RUN, CASES


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def controls():
    prior = json.loads((HERE / 'prior.json').read_text())
    ledger = ROOT / prior['controls_path']
    selected = [row for row in json.loads(ledger.read_text())['controls']
                if row['topology_seed'] in CASES]
    if digest(ledger) != prior['controls_sha256'] or len(selected) != prior['controls_count']:
        raise ValueError('matched control ledger differs')
    for row in selected:
        if (row['base_hash'] != CASES[row['topology_seed']][2] or
                digest(ROOT / row['result_path']) != row['result_sha256']):
            raise ValueError('matched control source/base differs')
    for index in range(6):
        if digest(ROOT / prior[f'next_arm_{index}_path']) != prior[f'next_arm_{index}_sha256']:
            raise ValueError('next-wave retained result differs')
    for topology in CASES:
        if digest(ROOT / prior[f'portfolio_{topology}_path']) != prior[f'portfolio_{topology}_sha256']:
            raise ValueError('overnight portfolio result differs')
    if digest(ROOT / WHEEL) != WHEEL_SHA:
        raise ValueError('proposal dependency wheel differs')


def authorized():
    row = json.loads((RUN / 'authorization.json').read_text())
    expected = dict(experiment='FOLLOWUP-WAVE-001',
        waves=[['POWER_REDISTRIBUTION:425', 'NATIVE_N:425', 'FIXED_U:425'],
               ['FAITHFUL_DONOR:423', 'PORTFOLIO:423', 'FIXED_U:423'],
               ['FAITHFUL_DONOR:426', 'PORTFOLIO:426', 'NATIVE_N:426']],
        science_arms=9, pilot_arms=[0], pilot_scored_seconds=2400,
        science_scored_seconds=14400, maximum_concurrency=3,
        no_automatic_retry=True, no_requeue=True,
        codabench_submission_change=False, ssh_alias='mlcloud-galvani',
        cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal')
    if any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('followup-wave authorization differs')
    return row


def prepare():
    if (RUN / 'deployment.json').exists():
        raise FileExistsError('followup-wave deployment already reserved')
    authorized()
    controls()
    tests = sorted((ROOT / 'lab/tests').glob('test_followup_*.py'))
    if {p.name for p in tests} != {
            'test_followup_campaign.py',
            'test_followup_faithful_donor.py',
            'test_followup_power_redistribution.py'}:
        raise ValueError('followup-wave focused test set incomplete')
    tests += [ROOT / f'lab/tests/test_{name}.py' for name in
              ('slurm_control_store', 'slurm_spec', 'slurm_controller',
               'slurm_controller_readback', 'slurm_controller_hardening',
               'slurm_cli', 'slurm_scheduler', 'mlcloud_remote_tasks',
               'mlcloud_smoke', 'resilient_remote_tasks',
               'resilient_remote_tasks_unknown_failure')]
    extras = [ROOT / WHEEL, ROOT / 'lab/correlated_proposals/runtime.json',
              ROOT / 'lab/public_reference/assets.json',
              ROOT / 'run_data/exp092/reference/rank4_compatible.py',
              ROOT / 'lab/quota_dev/controls.json',
              ROOT / 'lab/tests/test_probe_allocation.py', RUN / 'authorization.json',
              *tests]
    for folder in ('cma_population', 'probe_allocation'):
        extras += list((ROOT / 'lab' / folder).glob('*.py'))
    extras += list((ROOT / 'lab').glob('corpus_*.py'))
    paths = set(extras)
    for folder in ('campaigns', 'reset_age', 'public_panel', 'public_reference'):
        paths.update((ROOT / 'lab' / folder).glob('*.py'))
    paths.update(HERE.glob('*.py'))
    paths.update(HERE.glob('*.json'))
    paths.update(HERE.glob('*.md'))
    paths.update([ROOT / 'lab/__init__.py', ROOT / 'lab/parallel_context.py'])
    manifest = {str(path.relative_to(ROOT)): digest(path) for path in sorted(paths)}
    env = dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1')
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=',
        *map(str, tests)], cwd=ROOT, capture_output=True, text=True, env=env)
    receipt = dict(exit_code=result.returncode, stdout=result.stdout,
                   stderr=result.stderr,
                   tests=[str(path.relative_to(ROOT)) for path in tests],
                   at=datetime.now(timezone.utc).isoformat())
    if result.returncode:
        RUN.mkdir(parents=True, exist_ok=True)
        frozen(RUN / ('failed-tests-' + datetime.now(timezone.utc).strftime('%H%M%S%f') + '.json'), receipt)
        raise ValueError('followup-wave prelaunch tests failed')
    if any(digest(ROOT / name) != sha for name, sha in manifest.items()):
        raise ValueError('source changed during tests')
    local = bundle(here=HERE, run_dir=RUN, extra_paths=extras)
    if json.loads((local / 'manifest.json').read_text()) != manifest:
        raise ValueError('tested and frozen manifests differ')
    frozen(local / 'tests.json', receipt)
    return local


if __name__ == '__main__':
    print(prepare())

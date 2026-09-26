"""Freeze tested Q development source and a one-time campaign bundle."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.prepare import bundle
from lab.cma_population.protocol import WHEEL, WHEEL_SHA
from .protocol import ROOT, HERE, RUN, CASES


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    if (RUN/'deployment.json').exists():
        raise FileExistsError('development deployment already reserved')
    prior = json.loads((HERE/'prior.json').read_text())
    ledger = HERE/'controls.json'
    controls = json.loads(ledger.read_text())['controls']
    if (prior['control_receipt_sha256'] != digest(ledger) or len(controls) != 8 or
            prior['case_base_hashes'] != {str(s): base for s, _, _, base in CASES}):
        raise ValueError('reused-control audit differs')
    for control in controls:
        if digest(ROOT/control['result_path']) != control['result_sha256']:
            raise ValueError('retained control result differs')
    if digest(ROOT/WHEEL) != WHEEL_SHA:
        raise ValueError('CMA wheel drift')
    tests = sorted((ROOT/'lab/tests').glob('test_quota_dev*.py'))
    if not tests:
        raise ValueError('quota development tests missing')
    tests += sorted((ROOT/'lab/tests').glob('test_next_search*.py'))
    tests += [ROOT/f'lab/tests/test_{name}.py' for name in
              ('slurm_control_store', 'slurm_spec', 'slurm_controller',
               'slurm_controller_readback', 'slurm_controller_hardening',
               'slurm_cli', 'slurm_scheduler', 'mlcloud_remote_tasks',
               'mlcloud_smoke', 'resilient_remote_tasks',
               'resilient_remote_tasks_unknown_failure')]
    extras = [ROOT/WHEEL, ROOT/'lab/correlated_proposals/runtime.json',
              ROOT/'lab/public_reference/assets.json',
              ROOT/'run_data/exp092/reference/rank4_compatible.py',
              RUN/'authorization.json', *tests]
    for folder in ('probe_allocation', 'cma_population', 'proposal_followup',
                   'architecture_search', 'architecture_repair', 'next_search'):
        extras += list((ROOT/'lab'/folder).glob('*.py'))
    extras += [ROOT/'lab/architecture_search/prior.json',
               ROOT/'lab/next_search/prior.json']
    extras += list((ROOT/'lab').glob('corpus_*.py'))
    extras += list((ROOT/'lab/landscape_search').glob('*.py'))
    extras += [ROOT/'lab/landscape_search/prior.json']
    paths = set(extras)
    for folder in ('campaigns', 'reset_age', 'public_panel', 'public_reference'):
        paths.update((ROOT/'lab'/folder).glob('*.py'))
    paths.update(HERE.glob('*.py'))
    paths.update(HERE.glob('*.json'))
    paths.update(HERE.glob('*.md'))
    paths.update([ROOT/'lab/__init__.py', ROOT/'lab/parallel_context.py',
                  ROOT/'lab/tests/test_probe_allocation.py'])
    manifest = {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)}
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=',
        *map(str, tests)], cwd=ROOT, capture_output=True, text=True)
    receipt = dict(exit_code=result.returncode, stdout=result.stdout,
                   stderr=result.stderr, tests=[str(p.relative_to(ROOT)) for p in tests],
                   at=datetime.now(timezone.utc).isoformat())
    if result.returncode:
        RUN.mkdir(parents=True, exist_ok=True)
        frozen(RUN/('failed-tests-'+datetime.now(timezone.utc).strftime('%H%M%S%f')+'.json'), receipt)
        raise ValueError('quota development validation failed')
    if any(digest(ROOT/name) != sha for name, sha in manifest.items()):
        raise ValueError('source changed during tests')
    local = bundle(here=HERE, run_dir=RUN, extra_paths=extras)
    if json.loads((local/'manifest.json').read_text()) != manifest:
        raise ValueError('tested/frozen manifest differs')
    frozen(local/'tests.json', receipt)
    return local


if __name__ == '__main__':
    print(prepare())

"""Test, fingerprint and freeze the three-method source before submission."""
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.cma_population.protocol import WHEEL, WHEEL_SHA
from lab.probe_allocation.prepare import bundle
from .protocol import ROOT, HERE, RUN, BASE_HASH


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare():
    if (RUN/'deployment.json').exists():
        raise FileExistsError('second-wave deployment already reserved')
    prior = json.loads((HERE/'prior.json').read_text())
    ledger = ROOT/'lab/quota_dev/controls.json'
    controls = [c for c in json.loads(ledger.read_text())['controls']
                if c['topology_seed'] == 426]
    if (prior['control_receipt_sha256'] != digest(ledger) or
            prior['base_hash'] != BASE_HASH or len(controls) != prior['control_count'] or
            prior['control_result_sha256'] != {c['method']: c['result_sha256'] for c in controls}):
        raise ValueError('reused-control audit differs')
    for control in controls:
        if digest(ROOT/control['result_path']) != control['result_sha256']:
            raise ValueError('retained control result differs')
    if digest(ROOT/WHEEL) != WHEEL_SHA:
        raise ValueError('CMA wheel drift')
    method_tests = [ROOT/f'lab/tests/test_second_wave_{method}.py'
                    for method in ('refine', 'portfolio', 'drive', 'schedule')]
    if not all(path.is_file() for path in method_tests):
        raise ValueError('second-wave method tests incomplete')
    tests = sorted((ROOT/'lab/tests').glob('test_second_wave*.py'))
    tests += [ROOT/f'lab/tests/test_{name}.py' for name in
              ('slurm_control_store', 'slurm_spec', 'slurm_controller',
               'slurm_controller_readback', 'slurm_controller_hardening',
               'slurm_cli', 'slurm_scheduler', 'mlcloud_remote_tasks',
               'mlcloud_smoke', 'resilient_remote_tasks',
               'resilient_remote_tasks_unknown_failure')]
    extras = [ROOT/WHEEL, ROOT/'lab/correlated_proposals/runtime.json',
              ROOT/'lab/public_reference/assets.json',
              ROOT/'run_data/exp092/reference/rank4_compatible.py',
              ROOT/'lab/quota_dev/controls.json', RUN/'authorization.json', *tests]
    for folder in ('probe_allocation', 'cma_population', 'proposal_followup',
                   'architecture_search', 'architecture_repair', 'next_search',
                   'quota_dev', 'reset_age', 'landscape_search'):
        extras += list((ROOT/'lab'/folder).glob('*.py'))
    extras += [ROOT/'lab/architecture_search/prior.json',
               ROOT/'lab/next_search/prior.json',
               ROOT/'lab/landscape_search/prior.json',
               ROOT/'lab/__init__.py', ROOT/'lab/parallel_context.py',
               ROOT/'lab/tests/test_probe_allocation.py']
    extras += list((ROOT/'lab').glob('corpus_*.py'))
    paths = set(extras)
    for folder in ('campaigns', 'reset_age', 'public_panel', 'public_reference'):
        paths.update((ROOT/'lab'/folder).glob('*.py'))
    paths.update(HERE.glob('*.py'))
    paths.update(HERE.glob('*.json'))
    paths.update(HERE.glob('*.md'))
    manifest = {str(p.relative_to(ROOT)): digest(p) for p in sorted(paths)}
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=',
        *map(str, tests)], cwd=ROOT, capture_output=True, text=True)
    receipt = dict(exit_code=result.returncode, stdout=result.stdout,
                   stderr=result.stderr, tests=[str(p.relative_to(ROOT)) for p in tests],
                   at=datetime.now(timezone.utc).isoformat())
    if result.returncode:
        RUN.mkdir(parents=True, exist_ok=True)
        frozen(RUN/('failed-tests-'+datetime.now(timezone.utc).strftime('%H%M%S%f')+'.json'), receipt)
        raise ValueError('second-wave validation failed')
    if any(digest(ROOT/name) != sha for name, sha in manifest.items()):
        raise ValueError('source changed during tests')
    local = bundle(here=HERE, run_dir=RUN, extra_paths=extras)
    if json.loads((local/'manifest.json').read_text()) != manifest:
        raise ValueError('tested/frozen manifest differs')
    frozen(local/'tests.json', receipt)
    return local


if __name__ == '__main__':
    print(prepare())

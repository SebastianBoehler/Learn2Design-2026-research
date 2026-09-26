"""Validate authorization and freeze the tested fresh-panel source."""
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.cma_population.protocol import WHEEL, WHEEL_SHA
from lab.probe_allocation.prepare import bundle
from .protocol import ROOT, HERE, RUN, assignment

PRIOR_SHA = 'f0e7a2def4582f9559a43165cd3c0207ff99ece90e4078b54c268172857796e7'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def authorized():
    row = json.loads((RUN / 'authorization.json').read_text())
    expected = dict(experiment='FRESH-PANEL-001',
        arms=[f'{assignment(i)["method"]}:{assignment(i)["topology_seed"]}' for i in range(8)],
        mandatory_science_arms=6, conditional_science_arms=2,
        science_scored_seconds=14400, maximum_concurrency=4,
        no_automatic_retry=True, no_requeue=True,
        codabench_submission_change=False, ssh_alias='mlcloud-galvani',
        cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal')
    if row != expected:
        raise ValueError('fresh-panel authorization differs')
    return row


def prior_check():
    source = ROOT / 'lab/next_search/prior.json'
    stamp = json.loads((HERE / 'prior.json').read_text())
    if (stamp != dict(source='lab/next_search/prior.json', sha256=PRIOR_SHA,
            topology_seeds=[assignment(i * 2)['topology_seed'] for i in range(4)],
            graph_equivalence_closure_verified=False) or
            digest(source) != PRIOR_SHA or digest(ROOT / WHEEL) != WHEEL_SHA):
        raise ValueError('prior audit or proposal wheel differs')
    prior = json.loads(source.read_text())
    bases = json.loads((HERE / 'bases.json').read_text())
    if bases['graph_equivalence_closure_verified'] is not False:
        raise ValueError('graph-equivalence assertion differs')
    seen = set()
    for i in range(4):
        case = assignment(i * 2)
        base = bases['cases'][str(i)]
        topology = base['topology_string']
        if (base['topology_seed'] != case['topology_seed'] or
                base['optimizer_seed'] != case['optimizer_seed'] or
                base['proposal_seed'] != case['proposal_seed'] or
                base['size'] != 3 or not 1 <= base['source_power_count'] <= 8 or
                base['corpus_overlap'] is not False or
                topology in prior['topologies'] or topology in seen or
                base['base_hash'] in prior['base_hashes']):
            raise ValueError('frozen fresh-case audit differs')
        seen.add(topology)


def prepare():
    if (RUN / 'deployment.json').exists():
        raise FileExistsError('fresh-panel deployment already reserved')
    authorized()
    prior_check()
    tests = [ROOT / 'lab/tests/test_fresh_panel.py',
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
              ROOT / 'lab/next_search/prior.json',
              RUN / 'authorization.json', *tests]
    for folder in ('cma_population', 'probe_allocation', 'followup_wave'):
        extras += list((ROOT / 'lab' / folder).glob('*.py'))
    extras += list((ROOT / 'lab').glob('corpus_*.py'))
    paths = set(extras)
    for folder in ('campaigns', 'reset_age', 'public_panel', 'public_reference'):
        paths.update((ROOT / 'lab' / folder).glob('*.py'))
    paths.update(HERE.glob('*.py'))
    paths.update(HERE.glob('*.json'))
    paths.update(HERE.glob('*.md'))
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
        RUN.mkdir(parents=True, exist_ok=True)
        frozen(RUN / ('failed-tests-' + datetime.now(timezone.utc).strftime('%H%M%S%f') + '.json'), receipt)
        raise ValueError('fresh-panel prelaunch tests failed')
    if any(digest(ROOT / name) != sha for name, sha in manifest.items()):
        raise ValueError('source changed during tests')
    local = bundle(here=HERE, run_dir=RUN, extra_paths=extras)
    if json.loads((local / 'manifest.json').read_text()) != manifest:
        raise ValueError('tested and frozen manifests differ')
    frozen(local / 'tests.json', receipt)
    return local


if __name__ == '__main__':
    print(prepare())

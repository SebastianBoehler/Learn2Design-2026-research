"""Single-use dispatch only after a complete frozen audit and runtime gate."""
import argparse
import json
import os
from functools import partial
from lab.probe_allocation.prepare import bundle
from lab.probe_allocation.deploy import deploy, PRIOR_IDS
from lab.probe_allocation.plan import prepare_plan
from .protocol import ROOT, HERE, RUN_DIR, PREFIX


def prepare():
    prior = json.loads((HERE / 'prior.json').read_text())
    if not prior.get('archive_audit_complete') or prior['seed_matches']:
        raise ValueError('history inventory incomplete')
    runtime = json.loads((HERE / 'runtime.json').read_text())
    if not runtime.get('verified'):
        raise ValueError('offline dependency environment not verified')
    return bundle(HERE, RUN_DIR, [*(ROOT / 'lab/probe_allocation').glob('*.py'),
        *(ROOT / 'lab/refinement_clock').glob('*.py'),
        ROOT / 'lab/tests/test_correlated_proposals.py',
        ROOT / 'lab/tests/test_correlated_proposal_gates.py',
        ROOT / 'lab/tests/test_slurm_duration.py', HERE / 'ssh'])


def launch():
    os.environ['PATH'] = str(HERE) + os.pathsep + os.environ['PATH']
    plan = partial(prepare_plan, prefix=PREFIX, experiment='EXP-124-correlated-proposals',
                   module='lab.correlated_proposals.coordinator')
    return deploy(run_dir=RUN_DIR, prefix=PREFIX, experiment='EXP-124', plan_builder=plan,
        extra_tests=('correlated_proposals', 'correlated_proposal_gates', 'slurm_duration'),
        prior_ids=(*PRIOR_IDS, '2875931', '2875932', '2883666', '2883667', '2889067', '2889068'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=('prepare', 'launch'))
    print(prepare() if parser.parse_args().action == 'prepare' else launch(), flush=True)

"""One-shot EXP122 deployment through the shared held-submit controller."""
import argparse
from functools import partial
import json
from lab.probe_allocation.prepare import audit,bundle
from lab.probe_allocation.deploy import deploy,PRIOR_IDS
from lab.probe_allocation.plan import prepare_plan
from .protocol import ROOT,HERE,RUN_DIR,PREFIX,FRESH_SEEDS


def prepare():
    if not (HERE/'prior.json').exists():
        audit(HERE,FRESH_SEEDS,('refinement_clock','exp122'))
    extra = [*(ROOT/'lab/probe_allocation').glob('*.py'),
        ROOT/'lab/tests/test_refinement_clock.py',ROOT/'lab/tests/test_slurm_duration.py']
    return bundle(HERE,RUN_DIR,extra)


def launch():
    plan = partial(prepare_plan,prefix=PREFIX,experiment='EXP-122-refinement-clock',
        module='lab.refinement_clock.coordinator')
    return deploy(run_dir=RUN_DIR,prefix=PREFIX,experiment='EXP-122',plan_builder=plan,
        extra_tests=('refinement_clock','slurm_duration'),prior_ids=(*PRIOR_IDS,'2875931','2875932'))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=('prepare','launch'))
    print(prepare() if parser.parse_args().action=='prepare' else json.dumps(launch(),indent=2))

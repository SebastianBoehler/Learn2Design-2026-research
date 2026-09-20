"""One-shot EXP123 launch, never a retry entry point."""
import argparse
from functools import partial
from lab.probe_allocation.prepare import audit,bundle
from lab.probe_allocation.deploy import deploy,PRIOR_IDS
from lab.probe_allocation.plan import prepare_plan
from .protocol import ROOT,HERE,RUN_DIR,PREFIX,FRESH_SEEDS


def prepare():
    if not (HERE/'prior.json').exists():
        audit(HERE,FRESH_SEEDS,('gentle_refinement','exp123'))
    return bundle(HERE,RUN_DIR,[*(ROOT/'lab/probe_allocation').glob('*.py'),
        *(ROOT/'lab/refinement_clock').glob('*.py'),ROOT/'lab/tests/test_gentle_refinement.py',
        ROOT/'lab/tests/test_slurm_duration.py'])


def launch():
    plan = partial(prepare_plan,prefix=PREFIX,experiment='EXP-123-gentle-refinement',
        module='lab.gentle_refinement.coordinator')
    return deploy(run_dir=RUN_DIR,prefix=PREFIX,experiment='EXP-123',plan_builder=plan,
        extra_tests=('gentle_refinement','slurm_duration'),
        prior_ids=(*PRIOR_IDS,'2875931','2875932','2883666','2883667'))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action',choices=('prepare','launch'))
    print(prepare() if parser.parse_args().action=='prepare' else launch(),flush=True)

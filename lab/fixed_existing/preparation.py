"""Freeze exclusions, source, dependency wheel and focused test evidence."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.prepare import audit,bundle
from .protocol import ROOT,RUN,WHEEL,WHEEL_SHA

TESTS=('fixed_existing','proposal_followup','proposal_followup_contract','cma_population','cma_population_contract','night_queue','slurm_duration',
       'slurm_control_store','slurm_spec','slurm_controller','slurm_controller_readback',
       'slurm_controller_hardening','slurm_cli','slurm_scheduler','mlcloud_remote_tasks',
       'mlcloud_smoke','resilient_remote_tasks','resilient_remote_tasks_unknown_failure')


def prepare():
    if (RUN/'deployment.json').exists():raise FileExistsError('existing campaign; reconcile exact identity')
    here=ROOT/'lab/fixed_existing'
    from lab.proposal_followup.validate import validated
    from .protocol import BASELINE_SOURCE
    baseline=validated(ROOT/'run_data/proposal-followup/first-wave-20260921/arms/2',BASELINE_SOURCE,2)
    prior=json.loads((here/'prior.json').read_text())
    result=ROOT/'run_data/proposal-followup/first-wave-20260921/arms/2/result.json'
    if hashlib.sha256(result.read_bytes()).hexdigest()!=prior['result_sha256'] or baseline['identity']!=prior['identity']:
        raise ValueError('native reference drift')
    if hashlib.sha256((ROOT/WHEEL).read_bytes()).hexdigest()!=WHEEL_SHA:raise ValueError('wheel drift')
    paths=[ROOT/WHEEL,ROOT/'lab/correlated_proposals/runtime.json',
           ROOT/'lab/public_reference/assets.json',ROOT/'run_data/exp092/reference/rank4_compatible.py']
    paths+=list((ROOT/'lab/probe_allocation').glob('*.py'))
    paths+=list((ROOT/'lab/cma_population').glob('*.py'))
    paths+=list((ROOT/'lab/proposal_followup').glob('*.py'))
    paths+=[ROOT/f'lab/tests/test_{n}.py' for n in TESTS]
    local=bundle(here=here,run_dir=RUN,extra_paths=paths)
    tests=subprocess.run([sys.executable,'-m','pytest','-q','-o','addopts=',
        *[str(ROOT/f'lab/tests/test_{n}.py') for n in TESTS]],cwd=ROOT,capture_output=True,text=True)
    frozen(local/'tests.json',dict(exit_code=tests.returncode,stdout=tests.stdout,stderr=tests.stderr))
    if tests.returncode:raise ValueError('local source/control tests failed')
    manifest=json.loads((local/'manifest.json').read_text())
    if any(hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h for n,h in manifest.items()):
        raise ValueError('source changed during tests')
    return local


if __name__=='__main__':print(prepare())

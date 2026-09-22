"""Freeze exclusions, source, dependency wheel and focused test evidence."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.prepare import audit,bundle
from .protocol import ROOT,RUN,WHEEL,WHEEL_SHA

TESTS=('fixed_replication','proposal_followup','proposal_followup_contract','cma_population','cma_population_contract','night_queue','slurm_duration',
       'slurm_control_store','slurm_spec','slurm_controller','slurm_controller_readback',
       'slurm_controller_hardening','slurm_cli','slurm_scheduler','mlcloud_remote_tasks',
       'mlcloud_smoke','resilient_remote_tasks','resilient_remote_tasks_unknown_failure')


def prepare():
    if (RUN/'deployment.json').exists():raise FileExistsError('existing campaign; reconcile exact identity')
    here=ROOT/'lab/fixed_replication'
    if not (here/'prior.json').exists():
        staging=RUN/'prior-audit';staging.mkdir(parents=True,exist_ok=True)
        audit(staging,seeds=(423,424),excluded=('fixed_replication','fixed-replication'))
        row=json.loads((staging/'prior.json').read_text())
        prior=ROOT/'lab/correlated_proposals/prior.json'
        older=json.loads(prior.read_text())
        if not older['archive_audit_complete']:raise ValueError('historical archive audit incomplete')
        for key in ('base_hashes','topologies'):row[key]=sorted(set(row[key])|set(older[key]))
        row['archive_audit']=dict(path=str(prior.relative_to(ROOT)),sha256=hashlib.sha256(prior.read_bytes()).hexdigest())
        row['scope']+='; union with complete prior historical archive exclusions'
        frozen(here/'prior.json',row)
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

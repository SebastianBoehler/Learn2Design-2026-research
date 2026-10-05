"""Zero-evaluation infrastructure gate inside the replacement allocation."""
import argparse
import importlib.metadata
import os
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from lab.final_round_replacement.deployment import controls,save
from lab.final_round_campaign.validation import check_environment
from lab.round3_campaign.runtime import capture,check


def execute(root):
    root=Path(root).resolve(strict=True);m,p,specs=controls(root)
    policy=__import__('json').loads((root/'runtime-policy.json').read_text())
    if {n:importlib.metadata.version(n) for n in policy['packages']}!=policy['packages']:
        raise ValueError('replacement dependencies differ')
    runtime=capture(policy);save(root/'infra/runtime.json',runtime)
    check(runtime,policy);check_environment(root,runtime)
    job=runtime['job_id']
    from lab.final_round_campaign.validation import read
    if read(root/'lanes/SG/identity.json')!=specs['SG'].identity(job):raise ValueError('own infra identity differs')
    save(root/'infra/qualification.json',dict(status='validated',source_sha256=m['source_sha256'],job_id=job,
        runtime_compatibility_sha256=runtime['runtime_compatibility_sha256'],objective_evaluations=0))


if __name__=='__main__':
    os.umask(0o077);parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True)
    execute(parser.parse_args().root)

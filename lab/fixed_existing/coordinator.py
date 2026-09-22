"""Single-arm coordinator; write a historical paired comparison after validation."""
import argparse
from pathlib import Path
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.proposal_followup.coordinator import bound
from .protocol import enough_time
from .validate import validated
from .baseline import load,comparison


def run(root):
    source=bound(root,'science')
    if not enough_time():
        frozen(root/'science/result.json',dict(status='skipped',source=source,reason='full four-hour budget cannot fit'));return
    subprocess.run([sys.executable,'-m','lab.fixed_existing.worker','--root',str(root),'--index','0','--allocation','science'],check=True)
    row=validated(root/'arms/0',source,0)
    frozen(root/'science/result.json',dict(status='success',source=source,comparison=comparison(row,load(root))))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);run(p.parse_args().root)

"""One durable allocation; success requires source-specific validation."""
import argparse
from pathlib import Path
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.proposal_followup.coordinator import bound
from .validate import validated


def run(root, index, pilot=False):
    allocation = f'pilot-{index}' if pilot else f'lane-{index}'
    source = bound(root, allocation)
    command = [sys.executable,'-m','lab.flight_search.worker','--root',str(root),'--index',str(index)]
    if pilot:
        command.append('--pilot')
    subprocess.run(command,check=True)
    row = validated(root/('pilots' if pilot else 'arms')/str(index),source,index,pilot)
    frozen(root/allocation/'result.json', dict(status='success', source=source,
        assignment=row['assignment'], loss=row['loss'], horizon=row['horizon'],
        mechanism_validated=True, promotion_authorized=False))


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--index',type=int,required=True)
    parser.add_argument('--pilot',action='store_true')
    run(**vars(parser.parse_args()))

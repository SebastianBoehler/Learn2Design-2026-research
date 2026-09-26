"""Bind one Q development allocation to its raw result and validation."""
import argparse
from pathlib import Path
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.proposal_followup.coordinator import bound
from .validate import validated


def run(root, index):
    allocation = f'lane-{index}'
    source = bound(root, allocation)
    subprocess.run([sys.executable, '-m', 'lab.quota_dev.worker', '--root',
                    str(root), '--index', str(index)], check=True)
    row = validated(root/f'arms/{index}', source, index)
    frozen(root/allocation/'result.json', dict(status='success', source=source,
        assignment=row['assignment'], loss=row['loss'], horizon=row['horizon'],
        mechanism_validated=True, promotion_authorized=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    run(**vars(parser.parse_args()))

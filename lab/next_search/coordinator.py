"""Validate one exact Slurm arm before writing its terminal marker."""
import argparse
from pathlib import Path
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.proposal_followup.coordinator import bound
from .validate import validated


def run(root, index=None, pilot=False):
    allocation = 'pilot' if pilot else f'lane-{index}'
    source = bound(root, allocation)
    command = [sys.executable, '-m', 'lab.next_search.worker', '--root', str(root)]
    command += ['--pilot'] if pilot else ['--index', str(index)]
    subprocess.run(command, check=True)
    row = validated(root/('pilots/pilot' if pilot else f'arms/{index}'),
                    source, index=index, pilot=pilot)
    frozen(root/allocation/'result.json', dict(status='success', source=source,
        assignment=row['assignment'], loss=row['loss'], horizon=row['horizon'],
        mechanism_validated=True, promotion_authorized=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int)
    parser.add_argument('--pilot', action='store_true')
    run(**vars(parser.parse_args()))

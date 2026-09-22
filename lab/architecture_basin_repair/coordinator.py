"""Execute only a prospective BASIN423 arm with unchanged science and endpoint checks."""
import argparse
from pathlib import Path
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.proposal_followup.coordinator import bound
from lab.architecture_search.initialization import controls
from .validation import validated


def run(root, index):
    if type(index) is not int or index != 3:
        raise ValueError('repair coordinator restricted to BASIN423 arm 3')
    source = bound(root, f'lane-{index}')
    subprocess.run([sys.executable, '-m', 'lab.architecture_basin_repair.worker',
                    '--root', str(root), '--index', str(index)], check=True)
    native_controls = controls(root)
    row = validated(root / 'arms' / str(index), source, index, native_controls)
    native = native_controls[str(row['assignment']['topology_seed'])]
    frozen(root / f'lane-{index}/result.json', dict(
        status='success', source=source, index=index, loss=row['loss'],
        native_loss=native['loss'], candidate_minus_native=row['loss']-native['loss'],
        numerical_initialization_guard='absolute-1e-12-exact-ranks',
        promotion_authorized=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    run(**vars(parser.parse_args()))

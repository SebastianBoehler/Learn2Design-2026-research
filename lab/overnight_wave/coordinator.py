"""Bind a single Slurm allocation to one registered, validated science arm."""
import argparse
import json
from pathlib import Path

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.proposal_followup.coordinator import bound
from .protocol import assignment
from .validate import validated
from .worker import run


def execute(root, index, pilot=False):
    case = assignment(index, pilot=pilot)
    allocation = ('pilot' if pilot else 'arm') + f'-{index}'
    source = bound(root, allocation)
    run(root, index, pilot=pilot)
    row = validated(root / ('pilots' if pilot else 'arms') / str(index),
                    source, index, pilot=pilot)
    frozen(root / allocation / 'result.json', dict(status='success', source=source,
        method=case['method'], topology_seed=case['topology_seed'], pilot=pilot,
        loss=row['loss'], scored_seconds=row['scored_seconds'],
        promotion_authorized=False))
    print(json.dumps(dict(status='success', method=case['method'],
                          topology_seed=case['topology_seed'], loss=row['loss'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    parser.add_argument('--pilot', action='store_true')
    execute(**vars(parser.parse_args()))

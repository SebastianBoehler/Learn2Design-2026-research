"""Bind one allocation and persist validation before Slurm completion."""
import argparse
import json
from pathlib import Path

from lab.proposal_followup.coordinator import bound
from .protocol import assignment
from .worker import run
from .validate import validated


def execute(root, index, pilot=False):
    assignment(index, pilot=pilot)
    allocation = ('pilot' if pilot else 'lane')+f'-{index}'
    source = bound(root, allocation)
    run(root, index, pilot=pilot)
    row = validated(root/('pilots' if pilot else 'arms')/str(index),
                    source, index, pilot=pilot)
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
    frozen(root/allocation/'result.json', dict(status='success', source=source,
        method=row['method'], topology_seed=426, pilot=pilot,
        loss=row['loss'], scored_seconds=row['scored_seconds'],
        promotion_authorized=False))
    print(json.dumps(dict(status='success', method=row['method'], loss=row['loss'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    parser.add_argument('--pilot', action='store_true')
    execute(**vars(parser.parse_args()))

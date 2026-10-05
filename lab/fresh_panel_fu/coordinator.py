"""Bind one registered F/U arm to its exact Galvani allocation."""
import argparse
import json
import os
from pathlib import Path

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.identity import verify
from .protocol import assignment
from .validate import validated
from .worker import run


def execute(root, index):
    case = assignment(index)
    source = verify(root)
    allocation = f'arm-{index}'
    identity = json.loads((root / allocation / 'identity.json').read_text())
    if any(identity[k] != v for k, v in dict(source_sha256=source,
            job_id=os.environ['SLURM_JOB_ID'], cluster='galvani',
            user='gfh527', account='gehler').items()):
        raise ValueError('allocation owner or source differs')
    run(root, index)
    row = validated(root / 'arms' / str(index), source, index)
    frozen(root / allocation / 'result.json', dict(status='success', source=source,
        method=case['method'], topology_seed=case['topology_seed'], loss=row['loss'],
        s_result_sha256=case['s_result_sha256'], scored_seconds=row['scored_seconds'],
        promotion_authorized=False))
    print(json.dumps(dict(status='success', method=case['method'],
                          topology_seed=case['topology_seed'], loss=row['loss'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    execute(**vars(parser.parse_args()))

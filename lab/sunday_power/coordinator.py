"""Worker, persisted validation and allocation result form one tested boundary."""
import argparse
import json
import os
from pathlib import Path

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.identity import verify
from .protocol import assignment, read_decision
from .validate import validated
from .worker import run


def execute(root, index, mechanics=False):
    source = verify(root)
    choice = 'tangent' if mechanics else read_decision(root, source)['choice']
    case = assignment(index, choice, mechanics)
    key = f'{"mechanics" if mechanics else "arm"}-{index}'
    identity = json.loads((root / key / 'identity.json').read_text())
    if any(identity[k] != v for k, v in dict(source_sha256=source,
            job_id=os.environ['SLURM_JOB_ID'], cluster='galvani',
            user='gfh527', account='gehler').items()):
        raise ValueError('allocation owner or source differs')
    run(root, index, mechanics)
    row = validated(root / 'raw' / key, source, case)
    frozen(root / key / 'result.json', dict(status='success', source=source,
        assignment=case, loss=row['loss'], scored_seconds=row['scored_seconds'],
        promotion_authorized=False))
    print(json.dumps(dict(status='success', key=key, method=case['method'], loss=row['loss'])))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    parser.add_argument('--mechanics', action='store_true')
    execute(**vars(parser.parse_args()))

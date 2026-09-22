"""Run the unchanged architecture worker with one process-scoped guard repair."""
import argparse
import hashlib
from pathlib import Path

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from .validation import DIAGNOSTIC, matched


def run(root, index):
    if type(index) is not int or index != 3:
        raise ValueError('repair restricted to BASIN topology 423, arm 3')
    from lab.architecture_search import worker as original
    directory = Path(root) / 'arms' / str(index)
    previous = original.matched
    def checked(row, control):
        try:
            report = matched(directory, row, control)
        except Exception as exc:
            frozen(directory / DIAGNOSTIC, dict(status='failed', error=str(exc)))
            raise
        frozen(directory / DIAGNOSTIC, report)
        row['initialization_numerical_diagnostic'] = dict(
            file=DIAGNOSTIC, sha256=hashlib.sha256((directory / DIAGNOSTIC).read_bytes()).hexdigest())
    original.matched = checked
    try:
        return original.run(root, index)
    finally:
        original.matched = previous


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    run(**vars(parser.parse_args()))

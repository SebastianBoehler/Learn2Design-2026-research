"""Reuse the public-Objective runner; bind only this campaign's scientific policy."""
import argparse
import hashlib
from pathlib import Path
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from .binding import hooks
from .initialization import DIAGNOSTIC, matched
from .protocol import assignment


def run(root, index):
    from lab.architecture_search import worker as original, basin_portfolio
    from . import relax, exchange
    case = assignment(index)
    solver = {'RELAX': relax, 'EXCHANGE': exchange}[case['method']]
    directory = Path(root) / 'arms' / str(index)

    def checked(row, control):
        report = matched(directory, row, control)
        frozen(directory / DIAGNOSTIC, report)
        row['initialization_numerical_diagnostic'] = dict(file=DIAGNOSTIC,
            sha256=hashlib.sha256((directory / DIAGNOSTIC).read_bytes()).hexdigest())

    # The original runner dispatches non-QN methods through this callable.
    # These temporary Python bindings change no frozen file or remote source.
    with hooks([(original, 'assignment', assignment), (original, 'matched', checked),
                (basin_portfolio, 'run', solver.run)]):
        return original.run(root, index)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    run(**vars(parser.parse_args()))


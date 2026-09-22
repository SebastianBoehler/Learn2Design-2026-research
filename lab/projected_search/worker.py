"""Bind the third geometry policy to the same logged native-initialization runner."""
import argparse
import hashlib
from pathlib import Path
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.landscape_search.binding import hooks
from lab.landscape_search import initialization
from .protocol import assignment


def run(root, index):
    from lab.architecture_search import worker as original, basin_portfolio
    from . import solver
    assignment(index)
    directory = Path(root) / 'arms' / str(index)
    def checked(row, control):
        report = initialization.matched(directory, row, control)
        frozen(directory / initialization.DIAGNOSTIC, report)
        row['initialization_numerical_diagnostic'] = dict(file=initialization.DIAGNOSTIC,
            sha256=hashlib.sha256((directory / initialization.DIAGNOSTIC).read_bytes()).hexdigest())
    with hooks([(original, 'assignment', assignment),
                (initialization, 'assignment', assignment),
                (original, 'matched', checked), (basin_portfolio, 'run', solver.run)]):
        return original.run(root, index)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    run(**vars(parser.parse_args()))


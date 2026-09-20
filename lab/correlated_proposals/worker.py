"""Registered adapter for the shared source-bound probe and scored worker."""
import argparse
from pathlib import Path
from lab.probe_allocation.worker import run
from . import policy


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    parser.add_argument('--lane', choices=('a', 'b'), required=True)
    parser.add_argument('--probe', action='store_true')
    run(**vars(parser.parse_args()), policy=policy)

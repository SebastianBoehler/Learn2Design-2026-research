"""Fixed full-budget arm entry point; independent process for each arm."""
import argparse
from pathlib import Path
from .overnight import case
from .worker import run

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True, choices=(0,1))
    args = parser.parse_args()
    run(args.root, args.index, case=case(args.root, args.index))

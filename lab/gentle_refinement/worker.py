"""Probe/science adapter with a separately bounded diagnostic block."""
import argparse
from pathlib import Path
from lab.probe_allocation.worker import run
from . import policy


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--index',type=int,required=True)
    parser.add_argument('--lane',choices=('a','b'),required=True)
    parser.add_argument('--probe',action='store_true')
    args = parser.parse_args()
    if args.index==0 and not args.probe:
        from .diagnostic import run as diagnostic
        diagnostic(args.root,args.lane)
    else:
        run(**vars(args),policy=policy)

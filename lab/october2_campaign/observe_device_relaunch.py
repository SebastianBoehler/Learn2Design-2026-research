"""Read the two explicitly requested device-placement relaunch lanes only."""
import argparse
import json
from pathlib import Path
from .observe import observe

REMOTE='/mnt/lustre/work/gehler/gfh527/learn2design/october2d-20261002-two'
SOURCE='b8756027857a5627f6cd64251c7d2ef67f9c0e9c86be97e1ef82aa1545f59bcb'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    row=observe(parser.parse_args().output,remote=REMOTE,source=SOURCE)
    print(json.dumps({k:{'job_id':v.get('job_id'),'squeue':v.get('squeue')} for k,v in row['jobs'].items()},indent=2))

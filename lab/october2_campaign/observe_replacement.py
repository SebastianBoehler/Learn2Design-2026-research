"""Read the two explicitly approved replacement lanes, without resource mutations."""
import argparse
import json
from pathlib import Path
from .observe import observe

REMOTE='/mnt/lustre/work/gehler/gfh527/learn2design/october2r-20261002-two'
SOURCE='0082dafe4fc98267c42055292fd2351e316f4cbc0a540ab9e80fe1c0424a2b9f'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    row=observe(parser.parse_args().output,remote=REMOTE,source=SOURCE)
    print(json.dumps({k:{'job_id':v.get('job_id'),'squeue':v.get('squeue')} for k,v in row['jobs'].items()},indent=2))

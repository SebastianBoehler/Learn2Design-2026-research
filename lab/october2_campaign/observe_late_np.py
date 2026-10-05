"""Read only the explicitly authorized later NP allocation and its gate."""
import argparse
import json
from pathlib import Path
from .observe import observe

REMOTE='/mnt/lustre/work/gehler/gfh527/learn2design/october2np-20261002-one'
SOURCE='b67e00376d1571a612a3966502937d80197d443b31c2cb8a350f71a106330340'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    row=observe(parser.parse_args().output,remote=REMOTE,source=SOURCE)
    print(json.dumps({k:{'job_id':v.get('job_id'),'squeue':v.get('squeue')} for k,v in row['jobs'].items()},indent=2))

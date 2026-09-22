"""Execute exactly one complete arm; scheduler owns each lane's dependency."""
import argparse
from pathlib import Path
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.proposal_followup.coordinator import bound
from .validate import validated
from lab.architecture_search.initialization import controls


def run(root,index):
    source=bound(root,f'lane-{index}')
    subprocess.run([sys.executable,'-m','lab.maturation_search.worker','--root',str(root),'--index',str(index)],check=True)
    row=validated(root/'arms'/str(index),source,index,controls(root))
    native=controls(root)[str(row['assignment']['topology_seed'])]
    frozen(root/f'lane-{index}/result.json',dict(status='success',source=source,index=index,loss=row['loss'],native_loss=native['loss'],
        candidate_minus_native=row['loss']-native['loss'],promotion_authorized=False))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--index',type=int,required=True)
    run(**vars(p.parse_args()))

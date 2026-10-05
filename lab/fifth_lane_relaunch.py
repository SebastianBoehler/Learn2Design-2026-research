"""Prepare a fresh validator repair without editing or retrying released source."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

from lab.final_round_campaign.validation import verify_source,sha
from lab.final_round_campaign.package import encoded

ROOT=Path(__file__).resolve().parents[1]
PARENT=ROOT/'run_data/fifth-20261003/frozen-v1'
CAMPAIGN='FIFTH2-20261003'
REMOTE='/mnt/lustre/work/gehler/gfh527/learn2design/fifth2-20261003'


def replace_once(data,before,after):
    text=data.decode()
    if text.count(before)!=1:raise ValueError('frozen repair anchor differs: '+before)
    return text.replace(before,after,1).encode()


def prepare(output):
    output=Path(output).resolve()
    parent=verify_source(PARENT)
    members={n:(PARENT/n).read_bytes() for n in parent['files']}
    plan=json.loads(members['plan.json'])
    plan['campaign']=CAMPAIGN
    plan['target']['remote_root']=REMOTE
    plan['authority']['human_quote']='Specific validator repair/relaunch approval pending; original three-arm request retained.'
    members['plan.json']=encoded(plan)
    path='repo/lab/fifth_lane_campaign/contract.py'
    members[path]=replace_once(members[path],"CAMPAIGN = 'FIFTH-20261003'",f"CAMPAIGN = '{CAMPAIGN}'")
    members[path]=replace_once(members[path],'/learn2design/fifth-20261003','/learn2design/fifth2-20261003')
    path='repo/lab/fifth_lane_campaign/driver.py'
    members[path]=replace_once(members[path],"repo/lab/fifth_lane_validation.py","repo/lab/fifth_lane_validation_v2.py")
    members['repo/lab/fifth_lane_validation_v2.py']=(ROOT/'lab/fifth_lane_validation_v2.py').read_bytes()
    members['repair.json']=encoded(dict(parent_source_sha256=parent['source_sha256'],
        candidate_package_sha256=sha(PARENT/'packages/F5.zip'),algorithm_changes=False,
        change='Read original numeric archive loss from the hash-bound NPZ; verify JSON encoding against it. Empty +infinity archives permit finite feasible child insertion.',
        automatic_retries=False,automatic_replacements=False,approval_pending=True))
    files={n:hashlib.sha256(b).hexdigest() for n,b in sorted(members.items())}
    source=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
    output.mkdir(mode=0o700,parents=True,exist_ok=False)
    for name,data in members.items():
        path=output/name;path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        path.write_bytes(data);path.chmod(0o600)
    (output/'source-manifest.json').write_bytes(encoded(dict(source_sha256=source,files=files)))
    code='''import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from lab.fifth_lane_campaign.controls import prepare_controls
from lab.fifth_lane_campaign.contract import authority
r=Path(sys.argv[2]); p=json.loads((r/'plan.json').read_text())
source=json.loads((r/'source-manifest.json').read_text())['source_sha256']
prepare_controls(r,source,p)
row=authority(source); row['authorized']=False
(r/'authorization.json').write_text(json.dumps(row,indent=2)+'\\n')
'''
    subprocess.run([sys.executable,'-I','-B','-c',code,str(output/'repo'),str(output)],check=True)
    verify_source(output)
    return dict(source_sha256=source,parent_source_sha256=parent['source_sha256'],
        scientific_package_unchanged=True,authorization=False,remote_root=REMOTE)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    print(json.dumps(prepare(parser.parse_args().output),indent=2))

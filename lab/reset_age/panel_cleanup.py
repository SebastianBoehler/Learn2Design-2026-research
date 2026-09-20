"""Remove only the exact successful confirmation root after fresh evidence and queue checks."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from .panel_capture import registered
from .panel_evidence import validate_capture
from .transport import ssh

REMOTE = '''
import shutil
from datetime import datetime,timezone
root=Path(DEPLOYMENT['remote_root'])
if root.parent!=Path('/mnt/lustre/work/gehler/gfh527/learn2design') or root.name!=DEPLOYMENT['name']:
 raise ValueError('cleanup root mismatch')
queue=subprocess.check_output(['squeue','-h','-u','gfh527','-o','%i'],text=True)
ids={DEPLOYMENT['lanes'][lane][kind+'_job_id'] for lane in ('a','b') for kind in ('smoke','science')}
if ids.intersection(queue.split()):raise ValueError('registered confirmation job remains queued')
fresh=gather(root,DEPLOYMENT,terminal=True)
if {name:item['sha256'] for name,item in fresh['files'].items()}!=EXPECTED_HASHES:
 raise ValueError('remote confirmation evidence changed after validated capture')
if fresh['accounting']!=EXPECTED_ACCOUNTING:
 raise ValueError('confirmation accounting changed after validated capture')
shutil.rmtree(root)
if root.exists():raise ValueError('exact confirmation root remains after cleanup')
print(json.dumps(dict(removed_root=str(root),job_ids=sorted(ids),source=DEPLOYMENT['source'],
 queue_exclusion_verified=True,remaining_campaign_bytes=0,
 completed_at=datetime.now(timezone.utc).isoformat(),retained_inventory_sha256=INVENTORY_HASH)))
'''


def cleanup(index):
    record=json.loads(index.read_text());deployment=record['deployment'];registered(deployment)
    local=Path(deployment['local_root']);receipt=local/'cleanup.json';intent=local/'cleanup-intent.json'
    if receipt.exists() or intent.exists():
        raise FileExistsError('cleanup already recorded or uncertain; never repeat it automatically')
    report=validate_capture(index,terminal=True)
    if report['terminal_closure_validated'] is not True:
        raise ValueError('confirmation terminal lifecycle is not validated')
    root=Path(record['capture']);hashes=json.loads((root/'hashes.json').read_text())
    remote_hashes={name:digest for name,digest in hashes.items() if name not in ('capture-code.py','accounting.json')}
    accounting=json.loads((root/'accounting.json').read_text())
    report_path=local/'terminal-validation.json';save(report_path,report)
    code=Path(__file__).with_name('panel_capture_remote.py').read_text()
    code+='\nDEPLOYMENT='+repr(deployment)+'\nEXPECTED_HASHES='+repr(remote_hashes)
    code+='\nEXPECTED_ACCOUNTING='+repr(accounting)+'\nINVENTORY_HASH='+repr(record['hashes_sha256'])
    code+=REMOTE
    (local/'cleanup-code.py').write_text(code)
    save(intent,dict(deployment=deployment,capture=str(index.resolve()),
        validation_sha256=hashlib.sha256(report_path.read_bytes()).hexdigest(),
        cleanup_code_sha256=hashlib.sha256(code.encode()).hexdigest(),
        prepared_at=datetime.now(timezone.utc).isoformat()))
    result=json.loads(ssh('/usr/bin/python3 -c '+shlex.quote(code)))
    expected_ids=sorted(row['job_id'] for row in report['lifecycle']['jobs'])
    if (result['removed_root']!=deployment['remote_root'] or result['job_ids']!=expected_ids
            or result['source']!=deployment['source'] or result['queue_exclusion_verified'] is not True
            or result['retained_inventory_sha256']!=record['hashes_sha256']
            or result['remaining_campaign_bytes']!=0):
        raise ValueError('confirmation cleanup receipt mismatch; preserve intent for reconciliation')
    save(receipt,result)
    return receipt


if __name__ == '__main__':
    parser=argparse.ArgumentParser();parser.add_argument('capture',type=Path)
    print(cleanup(parser.parse_args().capture))

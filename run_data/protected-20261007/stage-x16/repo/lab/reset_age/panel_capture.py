"""Retain exact confirmation evidence without changing remote files or scheduler state."""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import shlex
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from lab.public_reference.identity import ROOT
from .transport import ssh


def registered(row):
    name = row['name']
    if (not re.fullmatch(r'exp108-confirmation-\d{8}-\d{6}-[0-9a-f]{8}',name)
            or row['stage'] != 'confirmation' or not re.fullmatch('[0-9a-f]{64}',row['source'])
            or name[-8:] != row['source'][:8]
            or Path(row['local_root']) != ROOT/'run_data/exp108'/name
            or Path(row['remote_root']) != Path('/mnt/lustre/work/gehler/gfh527/learn2design')/name
            or set(row['lanes']) != {'a','b'}):
        raise ValueError('confirmation capture is outside the registered deployment')
    jobs = [row['lanes'][lane][kind+'_job_id'] for lane in ('a','b') for kind in ('smoke','science')]
    if len(set(jobs)) != 4 or any(not isinstance(job,str) or not job.isdigit() for job in jobs):
        raise ValueError('confirmation capture needs four distinct exact registered job IDs')


def capture(pointer=ROOT/'run_data/exp108/latest.json', *, terminal=False):
    row = json.loads(pointer.read_text())
    registered(row)
    local = Path(row['local_root'])
    stamp = datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S-%f')
    target = local/('terminal-capture-' if terminal else 'capture-')
    target = target.with_name(target.name+stamp)
    target.mkdir(mode=0o700)
    module = Path(__file__).with_name('panel_capture_remote.py').read_text()
    command = module+'\nprint(json.dumps(gather('+repr(row['remote_root'])+','+repr(row)+',terminal='+repr(terminal)+')))'
    (target/'capture-code.py').write_text(command)
    hashes = {'capture-code.py':hashlib.sha256((target/'capture-code.py').read_bytes()).hexdigest()}
    try:
        payload = json.loads(ssh('/usr/bin/python3 -c '+shlex.quote(command)))
        for name,item in payload['files'].items():
            path = Path(name)
            if path.is_absolute() or '..' in path.parts or path.as_posix() != name:
                raise ValueError('invalid relative captured evidence path')
            blob = base64.b64decode(item['data'],validate=True)
            if hashlib.sha256(blob).hexdigest() != item['sha256']:
                raise ValueError('confirmation transfer hash mismatch')
            destination = target/path
            destination.parent.mkdir(parents=True,exist_ok=True)
            with destination.open('xb') as output:
                output.write(blob)
            hashes[name] = item['sha256']
        save(target/'accounting.json',payload['accounting'])
        hashes['accounting.json'] = hashlib.sha256((target/'accounting.json').read_bytes()).hexdigest()
        save(target/'hashes.json',hashes)
        index = dict(deployment=row,capture=str(target),terminal=terminal,
            captured_at=datetime.now(timezone.utc).isoformat(),
            hashes_sha256=hashlib.sha256((target/'hashes.json').read_bytes()).hexdigest())
        path = local.parent/('terminal-capture-' if terminal else 'capture-')
        path = path.with_name(path.name+stamp+'.json')
        save(path,index)
        return path
    except Exception as error:
        save(target/'capture-error.json',dict(error=str(error),deployment=row,verified_sha256=hashes))
        raise


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--terminal',action='store_true')
    args = parser.parse_args()
    print(capture(terminal=args.terminal))

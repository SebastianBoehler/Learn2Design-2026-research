"""Bounded standard-library capture of a single registered confirmation root."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess


def gather(root, deployment, *, terminal=False):
    root = Path(root)
    def safe(path):
        if not path.is_relative_to(root) or '..' in path.parts:
            raise ValueError('confirmation evidence escapes its registered root')
        for parent in (path,*path.parents):
            if parent.is_symlink():
                raise ValueError('confirmation evidence must not follow symlinks')
            if parent == root:
                break
        return path
    def read(path):
        return json.loads(safe(path).read_text())
    def listed(directory, pattern):
        return list(safe(directory).glob(pattern))
    paths = listed(root,'*.json')+listed(root/'failures','*.json')
    accounting = {}
    for lane in ('a','b'):
        for kind in ('smoke','science'):
            directory = root/lane/kind
            identity = read(directory/'identity.json')
            job = deployment['lanes'][lane][kind+'_job_id']
            expected = dict(cluster='galvani',user='gfh527',account='gehler',
                            source_sha256=deployment['source'],job_id=job,
                            task_id=deployment['name']+'-'+lane+'-'+kind,
                            job_name=deployment['name']+'-'+lane+'-'+kind)
            if any(identity.get(k) != v for k,v in expected.items()):
                raise ValueError('confirmation capture job identity mismatch')
            text = subprocess.check_output(['sacct','-X','-n','-P','-j',job,
                '--format=JobID,User,Account,State,ExitCode,ElapsedRaw,AllocTRES,NodeList,Start,End,Partition,QOS'],text=True)
            rows = [line.split('|') for line in text.splitlines() if line.split('|')[0] == job]
            if len(rows) != 1 or rows[0][1:3] != ['gfh527','gehler']:
                raise ValueError('confirmation accounting identity missing or mismatched')
            observer = root/'observer'/identity['task_id']
            if terminal:
                outcome = read(directory/'outcome.json')
                ended = read(directory/'terminal.json')
                state = read(observer/'state.json')
                if (rows[0][3:5] != ['COMPLETED','0:0'] or ended['state'] != 'COMPLETED'
                        or ended['exit_code'] != '0:0' or outcome['status'] != 'success'
                        or state['status'] != 'success'):
                    raise ValueError('confirmation terminal capture requires successful closure')
            accounting[lane+'/'+kind] = text
            paths += listed(directory,'*.json')
            paths += listed(directory/'control','*')+listed(directory/'logs','*')
            paths += [observer/name for name in ('state.json','request.json','task.log')]
        for index in range(5):
            block = root/'blocks'/str(index)/lane
            paths += listed(block,'*.json')+listed(block/'raw','*.json')
            paths += listed(block/'raw','*.npz')
    files = {}
    for path in sorted(set(paths)):
        safe(path)
        if not path.exists():
            continue
        if not path.is_file():
            raise ValueError('unexpected non-file confirmation evidence')
        blob = path.read_bytes()
        files[path.relative_to(root).as_posix()] = dict(
            sha256=hashlib.sha256(blob).hexdigest(),data=base64.b64encode(blob).decode())
    return dict(files=files,accounting=accounting,terminal=terminal)

"""Immutable block identities and bounded, failure-aware shared-filesystem waits."""
import json
import math
from pathlib import Path
import re
import time
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from .panel_schedule import assignment


def create_context(root, source, lane, index):
    topology, method = assignment(lane,index)
    root = root.resolve()
    if not re.fullmatch('[0-9a-f]{64}',source):
        raise ValueError('invalid confirmation source')
    directory = root/'blocks'/str(index)/lane
    directory.mkdir(parents=True,exist_ok=False)
    path = directory/'confirmation-context.json'
    save(path,dict(root=str(root),source=source,index=index,lane=lane,
                   topology=topology,method=method))
    return path


def read_context(path, source, topology, method, job_id, *, retained_from=None):
    row = json.loads(path.read_text())
    root = Path(row['root'])
    evidence_root = root
    if retained_from is not None:
        if root != Path(retained_from) or not root.is_absolute():
            raise ValueError('retained confirmation root differs from deployment')
        evidence_root = path.absolute().parents[3]
    expected = evidence_root/'blocks'/str(row['index'])/row['lane']/'confirmation-context.json'
    pair = assignment(row['lane'],row['index'])
    if (not root.is_absolute() or path.resolve() != expected or row['source'] != source
            or (row['topology'],row['method']) != pair or topology != pair[0]
            or method is not None and method != pair[1]):
        raise ValueError('confirmation block identity mismatch')
    require_job(evidence_root,source,row['lane'],job_id)
    return row


def require_job(root, source, lane, job_id):
    assignment(lane,0)
    jobs = json.loads((root/'jobs.json').read_text())
    ids = jobs['jobs']
    if (jobs['source'] != source or set(ids) != {'a','b'} or ids['a'] == ids['b']
            or any(not isinstance(v,str) or not v.isdigit() for v in ids.values())
            or ids[lane] != job_id):
        raise ValueError('confirmation allocation identity mismatch')


def wait_for(path, root, timeout):
    if not math.isfinite(timeout) or timeout < 0:
        raise ValueError('invalid confirmation wait budget')
    deadline = time.monotonic()+timeout
    while True:
        require_no_failure(root)
        if path.exists():
            return json.loads(path.read_text())
        remaining = deadline-time.monotonic()
        if remaining <= 0:
            raise TimeoutError('confirmation peer readiness deadline exceeded')
        time.sleep(min(1,remaining))


def require_no_failure(root):
    if any((root/'failures'/f'{lane}.json').exists() for lane in ('a','b')):
        raise RuntimeError('confirmation lane failed; no further block admission')


def read_starts(directories, source, topology, *, retained_from=None):
    starts = {}
    if len({directory.resolve().parents[2] for directory in directories.values()}) != 1:
        raise ValueError('confirmation pair must share one evidence root')
    for lane in ('a','b'):
        directory = directories[lane]
        row = json.loads((directory/'scored-start.json').read_text())
        _, method = assignment(lane,topology-1000001)
        context = read_context(directory/'confirmation-context.json',source,
                               topology,method,row['job_id'],retained_from=retained_from)
        if context['lane'] != lane or row != dict(context,job_id=row['job_id'],
                                                 scoring_started_at=row['scoring_started_at']):
            raise ValueError('confirmation scored-start identity mismatch')
        starts[lane] = row
    return starts

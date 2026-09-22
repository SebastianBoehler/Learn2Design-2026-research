"""Pure local reconstruction of scored endpoints and retained array identities."""
import hashlib
import json
import math
import numpy as np
from lab.public_reference.screen_audit import array_identity
from lab.public_panel.evidence import runtime_gate
from .protocol import assignment,GENERATIONS,ISLANDS,POPULATION,CMA_VERSION


def arrays(directory,record):
    p=directory/record['file']
    if p.name!=record['file'] or hashlib.sha256(p.read_bytes()).hexdigest()!=record['sha256']:
        raise ValueError('array file identity differs')
    with np.load(p,allow_pickle=False) as data:
        if set(data.files)!=set(record['arrays']):raise ValueError('array inventory differs')
        for name in data.files:
            if array_identity(data[name])!=record['arrays'][name]:raise ValueError('array bytes differ')


def validated(directory,source,index):
    raw=(directory/'result.json').read_bytes();row=json.loads(raw)
    stamp=json.loads((directory/'validated.json').read_text())
    if (row['source']!=source or row['assignment']!=assignment(index) or row['status']!='success'
            or row['cma_version']!=CMA_VERSION or stamp['source']!=source
            or stamp['assignment']!=row['assignment'] or hashlib.sha256(raw).hexdigest()!=stamp['result_sha256']):
        raise ValueError('unbound result identity')
    for name,sha in row['files'].items():
        if (directory/name).name!=name or hashlib.sha256((directory/name).read_bytes()).hexdigest()!=sha:
            raise ValueError('retained result evidence differs')
    runtime_gate(row['runtime'])
    if row['method']!=assignment(index)['method'] or not math.isfinite(row['loss']) or row['entry_eval_count']!=0 or not 14400<=row['scored_seconds']<=14430:
        raise ValueError('clock boundary invalid')
    start=json.loads((directory/'scored-start.json').read_text())
    if start['assignment']!=assignment(index) or start['entry_eval_count']!=0 or start['source']!=source:raise ValueError('preclock evaluations')
    trace=json.loads((directory/'curve.json').read_text());last=-1;best=math.inf;count=0
    for event in trace:
        if event['seconds']<last or not math.isfinite(event['seconds']):raise ValueError('invalid time ordering')
        last=event['seconds'];count+=len(event['losses'])
        for loss,flag in zip(event['losses'],event['feasible'],strict=True):
            if type(flag) is not bool:raise ValueError('invalid feasibility')
            if loss is not None and not math.isfinite(loss):raise ValueError('nonfinite retained loss')
            if flag and loss is not None and event['seconds']<=14400:best=min(best,loss)
    if best!=row['loss'] or count!=row['eval_count'] or last<14370:raise ValueError('endpoint reconstruction failed')
    for name in ('initial_screen','selected_starts'):arrays(directory,row[name])
    if row['initial_screen']['arrays']['candidates']['shape'][0]!=1024 or row['selected_starts']['arrays']['candidates']['shape'][0]!=16:
        raise ValueError('native population incomplete')
    if row['method'] in ('D','U'):
        for name in ('proposal_arrays','handoff_pool'):arrays(directory,row[name])
        p=row['proposal']
        if p['evaluations']!=GENERATIONS*ISLANDS*POPULATION or p['generations']!=GENERATIONS*ISLANDS:
            raise ValueError('proposal work incomplete')
    from lab.proposal_followup.validation import pools
    pools(directory,row)
    return row

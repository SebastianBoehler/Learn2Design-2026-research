"""Independent local verification of immutable short and full overnight evidence."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.public_reference.screen_audit import verify_arrays,array_identity
from lab.public_reference.phases import mechanism_failures
from lab.public_panel.evidence import runtime_gate
from .overnight import validated_row
from .coordinator import assess
from .policy import choose,validate_change


def arm(directory,source):
    row=validated_row(directory);stop=row['assignment']['stop_seconds']
    if row['source']!=source or row['status']!='success':raise ValueError('unbound arm')
    runtime_gate(row['runtime'])
    if mechanism_failures(row['phase_log']):raise ValueError('scientific phase failure')
    verify_arrays(row,directory/'result.json',row['algorithm_source']['original_sha256'])
    start=json.loads((directory/'scored-start.json').read_text())
    if start['source']!=source or start['entry_eval_count']!=0 or row['entry_eval_count']!=0:
        raise ValueError('preclock evaluations')
    trace=json.loads((directory/'curve.json').read_text());best=math.inf;count=0;last=-1
    cutoffs=(900,1800) if stop==1800 else (1800,3600,7200,10800,14400)
    curve={str(t):math.inf for t in cutoffs}
    for event in trace:
        t=event['seconds']
        if not math.isfinite(t) or t<last:raise ValueError('invalid clock')
        last=t;count+=len(event['losses'])
        for loss,flag in zip(event['losses'],event['feasible'],strict=True):
            if type(flag)!=bool or (loss is not None and not math.isfinite(loss)):
                raise ValueError('invalid scored observation')
            if flag and loss is not None:
                if t<=stop:best=min(best,loss)
                for cutoff in cutoffs:
                    if t<=cutoff:curve[str(cutoff)]=min(curve[str(cutoff)],loss)
    if best!=row['loss'] or count!=row['eval_count'] or last<stop-30 or not stop<=row['scored_seconds']<=stop+30:
        raise ValueError('endpoint reconstruction differs')
    decision=row['intervention'];record=decision['arrays'];file=directory/record['file']
    if hashlib.sha256(file.read_bytes()).hexdigest()!=record['sha256']:raise ValueError('intervention file changed')
    with np.load(file,allow_pickle=False) as values:
        if set(values.files)!=set(record['arrays']):raise ValueError('intervention inventory changed')
        for name in values.files:
            if array_identity(values[name])!=record['arrays'][name]:raise ValueError('intervention array changed')
        before={k:values['before_'+k] for k in ('x','m','v','merit')}
        after={k:values['after_'+k] for k in before}
        validate_change(before,after,decision)
    vector=lambda values:np.asarray([np.nan if v is None else v for v in values])
    selected=choose(vector(decision['reference_merit']),vector(decision['current_merit']),
                    vector(decision['kick_seconds']),decision['reference_seconds']).tolist()
    if selected!=decision['selected'] or decision['applied']!=(row['method']=='P' and bool(selected)):
        raise ValueError('intervention selection differs')
    return row,dict(method=row['method'],topology=row['assignment']['topology_seed'],loss=best,
        cutoffs=curve,eval_count=count,applied=decision['applied'],selected=selected,
        survivor_reset_invariants=True,full_initial_pool=True,result_sha256=hashlib.sha256((directory/'result.json').read_bytes()).hexdigest())


def close(root,receipt,index):
    rec=json.loads(receipt.read_text());source=rec['source']
    manifest=json.loads((root/'manifest.json').read_text())
    if hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()!=source:
        raise ValueError('source manifest differs')
    inventory=json.loads(index.read_text())
    for item in inventory:
        p=root/item['path']
        if p.stat().st_size!=item['size'] or hashlib.sha256(p.read_bytes()).hexdigest()!=item['sha256']:
            raise ValueError('raw retention mismatch: '+item['path'])
    identity=json.loads((root/'science/identity.json').read_text())
    if any(identity[k]!=v for k,v in dict(source_sha256=source,job_id=rec['jobs']['science'],
                                         cluster='galvani',user='gfh527',account='gehler').items()):
        raise ValueError('exact science identity differs')
    rows=[];checks=[]
    for directory in sorted((root/'arms').iterdir(),key=lambda p:int(p.name)):
        row,check=arm(directory,source);rows.append(row);checks.append(check)
    stored=json.loads((root/'science/result.json').read_text())
    if len(rows)==6:
        summary=assess(rows)
        if any(stored[k]!=v for k,v in summary.items()):raise ValueError('pilot aggregate differs')
    elif len(rows)==2:
        p,n=rows
        if p['method']!='P' or n['method']!='N' or p['identity']!=n['identity']:
            raise ValueError('full pair inputs differ')
        if p['screen_audit']['screens'][0]['arrays']['candidates']!=n['screen_audit']['screens'][0]['arrays']['candidates']:
            raise ValueError('full pair pools differ')
        delta=p['loss']-n['loss']
        if stored['candidate_minus_native']!=delta or stored['propose_broader_replicates']!=(delta<=-.01):
            raise ValueError('full endpoint decision differs')
        summary=dict(candidate_minus_native=delta,propose_broader_replicates=delta<=-.01,
            selected_starts_equal=p['screen_audit']['selected_starts']['arrays']==n['screen_audit']['selected_starts']['arrays'],
            cutoff_effects={k:checks[0]['cutoffs'][k]-checks[1]['cutoffs'][k] for k in checks[0]['cutoffs']},
            fresh_evidence=False,full_budget=True)
    else:raise ValueError('unexpected arm count')
    result=dict(source=source,jobs=rec['jobs'],verified_at=datetime.now(timezone.utc).isoformat(),
        files_verified=len(inventory),bytes_verified=sum(r['size'] for r in inventory),arms=checks,
        summary=summary,promotion_authorized=False,remote_data_retained=True,
        inventory_sha256=hashlib.sha256(index.read_bytes()).hexdigest())
    frozen(root/'local-verification.json',result)
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True)
    p.add_argument('--receipt',type=Path,required=True);p.add_argument('--index',type=Path,required=True)
    close(**vars(p.parse_args()))

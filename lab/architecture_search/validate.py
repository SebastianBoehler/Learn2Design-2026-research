"""Reconstruct the full scored curve and every actual logged search evaluation."""
import hashlib
import json
import math
import numpy as np
from lab.proposal_followup.validate import arrays
from lab.public_panel.evidence import runtime_gate
from lab.public_reference.identity import ASSETS
from lab.reset_age.patch import fork_identity
from .protocol import assignment
from .initialization import matched,initializer_source


def canonical_losses(values):
    values=np.asarray(values,dtype=float)
    return np.where(np.isfinite(values),values,np.nan)


def initialization(directory,row,losses,feasible):
    reference=ASSETS/'rank4_compatible.py'
    expected=dict(parent_native=fork_identity(reference,False),initializer_sha256=
                  hashlib.sha256(initializer_source(reference).encode()).hexdigest())
    if row['initialization_source']!=expected:raise ValueError('initializer source differs')
    with np.load(directory/row['initial_screen']['file'],allow_pickle=False) as screen:
        if screen['candidates'].shape[0]!=1024 or screen['losses'].shape!=(1024,) or screen['feasible'].shape!=(1024,):
            raise ValueError('initial screen dimensions differ')
        np.testing.assert_array_equal(canonical_losses(screen['losses']),np.asarray(losses[:1024]))
        np.testing.assert_array_equal(screen['feasible'],np.asarray(feasible[:1024]))


def logged_calls(data,state):
    """Replay fixed batches and request boundaries, including cross-shard requests."""
    n=len(data['loss']);points=data['points'];calls=requested=offset=0
    if points.ndim!=2 or data['grad'].shape!=points.shape:raise ValueError('evaluation geometry differs')
    for name in ('loss','feasible','penalty','seconds','gradient_call','requested','request_id'):
        if data[name].shape!=(n,):raise ValueError('evaluation row alignment differs')
    for name in ('feasible','gradient_call','requested'):
        if data[name].dtype.kind!='b':raise ValueError('evaluation flags are not boolean')
    if data['request_id'].dtype.kind not in 'iu':raise ValueError('request identity is not integer')
    while offset<n:
        gradient=bool(data['gradient_call'][offset]);chunk=4 if gradient else 8
        end=offset+chunk
        if end>n:raise ValueError('partial retained fixed batch')
        part=slice(offset,end);rid=int(data['request_id'][offset])
        if (not np.all(data['gradient_call'][part]==gradient) or
                not np.all(data['request_id'][part]==rid) or
                not np.all(data['seconds'][part]==data['seconds'][offset])):
            raise ValueError('fixed batch identity differs')
        mask=data['requested'][part];count=int(mask.sum())
        if count<1 or not np.array_equal(mask,np.arange(chunk)<count):raise ValueError('invalid requested padding mask')
        if rid<1:raise ValueError('invalid request identity')
        prior=state.get('request_id',0)
        if rid==prior:
            if state['padded'] or state['gradient']!=gradient:raise ValueError('request continued after padding or changed mode')
        elif rid!=prior+1:raise ValueError('request sequence differs')
        if count<chunk:
            np.testing.assert_array_equal(points[offset+count:end],np.repeat(points[offset+count-1:offset+count],chunk-count,axis=0))
        if not gradient and not np.isnan(data['grad'][part]).all():raise ValueError('value-only batch claims gradients')
        state.update(request_id=rid,padded=count<chunk,gradient=gradient)
        calls+=1;requested+=count;offset=end
    return calls,requested


def mechanism(directory,row):
    events=[json.loads(x) for x in (directory/'events.jsonl').read_text().splitlines()]
    if row['method']=='QN':
        start=[e for e in events if e['event']=='qn_start']
        iterations=[e for e in events if e['event']=='qn_iteration']
        if len(start)!=1 or start[0]['chains']!=8 or start[0]['memory']!=8 or not iterations:raise ValueError('QN mechanism missing')
        for event in iterations:
            accepted=set(event['accepted']);failed=set(event['failed'])
            if accepted & failed or accepted|failed!=set(range(8)):raise ValueError('QN slot partition differs')
            if not set(event['curvature_admitted'])<=accepted:raise ValueError('unevaluated curvature')
            if any(event['alpha'][i] not in [2.**-k for k in range(8)] for i in accepted):raise ValueError('invalid line-search step')
        return dict(iterations=len(iterations),accepted=sum(len(e['accepted']) for e in iterations),
                    curvature_updates=sum(len(e['curvature_admitted']) for e in iterations),
                    restart_events=sum(e['event']=='qn_restart' for e in events))
    from .basin_portfolio import Population,replace_scouts
    starts=[e for e in events if e['event']=='basin_start'];replacements=[e for e in events if e['event']=='basin_replacement']
    if len(starts)!=1 or len(replacements)!=2:raise ValueError('incomplete basin cohorts')
    with np.load(directory/'initial-screen.npz',allow_pickle=False) as screen:
        candidates,merits=screen['candidates'],screen['merits']
    rng=np.random.default_rng(row['assignment']['proposal_seed'])
    for i,event in enumerate(replacements):
        if event['event_seconds']!=starts[0]['events'][i]:raise ValueError('cohort schedule drift')
        with np.load(directory/event['retained']['file'],allow_pickle=False) as saved:
            pop=Population(**{k:saved['before_'+k].copy() for k in Population.__dataclass_fields__})
            replay,metadata=replace_scouts(pop,candidates,merits,rng,event['actual_seconds'],event['event_seconds'])
            for name,value in replay.items():np.testing.assert_array_equal(value,saved[name])
            for name,value in metadata.items():
                if event[name]!=value:raise ValueError('cohort metadata differs')
    return dict(cohorts=2,scouts_replaced=8,protected_anchors=8)


def validated(directory,source,index,controls):
    blob=(directory/'result.json').read_bytes();row=json.loads(blob);stamp=json.loads((directory/'validated.json').read_text())
    if row['source']!=source or row['assignment']!=assignment(index) or row['method']!=assignment(index)['method'] or row['status']!='success':raise ValueError('result identity differs')
    if stamp['source']!=source or stamp['assignment']!=assignment(index) or stamp['result_sha256']!=hashlib.sha256(blob).hexdigest():raise ValueError('result stamp differs')
    for name,digest in row['files'].items():
        if (directory/name).name!=name or hashlib.sha256((directory/name).read_bytes()).hexdigest()!=digest:raise ValueError('raw file differs')
    runtime_gate(row['runtime']);matched(row,controls[str(row['assignment']['topology_seed'])])
    start=json.loads((directory/'scored-start.json').read_text())
    if start['source']!=source or start['assignment']!=assignment(index) or start['entry_eval_count']!=0 or row['entry_eval_count']!=0:raise ValueError('invalid logging boundary')
    if not 14400<=row['scored_seconds']<=14430:raise ValueError('incomplete budget')
    trace=json.loads((directory/'curve.json').read_text());last=-1.;best=math.inf;losses=[];feasible=[];times=[]
    for e in trace:
        if not math.isfinite(e['seconds']) or e['seconds']<last:raise ValueError('invalid curve clock')
        last=e['seconds']
        for loss,flag in zip(e['losses'],e['feasible'],strict=True):
            if type(flag) is not bool or (loss is not None and not math.isfinite(loss)):raise ValueError('invalid curve value')
            losses.append(np.nan if loss is None else loss);feasible.append(flag);times.append(last)
            if flag and loss is not None and last<=14400:best=min(best,loss)
    if best!=row['loss'] or last<14370 or len(losses)!=row['eval_count']:raise ValueError('endpoint reconstruction differs')
    for key in ('initial_screen','selected_starts'):arrays(directory,row[key])
    initialization(directory,row,losses,feasible)
    evidence=row['search_evidence'];offset=1024;requested=0;calls=0;request_state={}
    for record in evidence['evaluation_shards']:
        arrays(directory,record)
        with np.load(directory/record['file'],allow_pickle=False) as data:
            size=len(data['loss'])
            np.testing.assert_array_equal(canonical_losses(data['loss']),np.asarray(losses[offset:offset+size]))
            np.testing.assert_array_equal(data['feasible'],np.asarray(feasible[offset:offset+size]))
            np.testing.assert_array_equal(data['seconds'],np.asarray(times[offset:offset+size]))
            if not np.isfinite(data['points']).all():raise ValueError('nonfinite evaluated coordinates')
            batch_calls,batch_requested=logged_calls(data,request_state)
            calls+=batch_calls;requested+=batch_requested;offset+=size
    if offset!=len(losses) or offset-1024!=evidence['actual_evaluations'] or requested!=evidence['requested_evaluations']:raise ValueError('evaluation coverage incomplete')
    if evidence['padding_evaluations']!=evidence['actual_evaluations']-requested:raise ValueError('padding accounting differs')
    if calls!=evidence['calls']:raise ValueError('fixed batch call accounting differs')
    for record in evidence['retained'].values():arrays(directory,record)
    mechanism(directory,row)
    return row

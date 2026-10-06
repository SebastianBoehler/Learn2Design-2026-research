"""Exact raw/decisions and same-runtime arithmetic for retained transitions."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.final_round_campaign.validation import validate as endpoint_validation,read,sha


def numeric(actual,expected,label):
    import numpy as np
    a,b=np.asarray(actual),np.asarray(expected)
    if a.shape!=b.shape:raise ValueError(label+' shape')
    if a.dtype!=b.dtype:raise ValueError(label+' dtype')
    if not np.array_equal(a,b,equal_nan=a.dtype.kind in 'fc' and b.dtype.kind in 'fc'):
        raise ValueError(label+' exact')
    if a.dtype.kind=='f' and not np.array_equal(np.signbit(a[a==0]),np.signbit(b[b==0])):
        raise ValueError(label+' signed zero')


def checked_calls(a, raws):
    import numpy as np
    starts,seconds,losses,flags=(np.asarray(a[k]) for k in
                                ('call_start','call_seconds','call_loss','call_flags'))
    n=len(starts)
    if (n == 0 or starts.ndim != 1 or seconds.shape != (n,) or losses.ndim != 2
            or flags.shape != losses.shape or losses.shape[0] != n
            or np.any(np.diff(starts)<=0) or np.any(np.diff(seconds)<0)):
        raise ValueError('call receipt cardinality/order differs')
    points=np.asarray(a['call_points'])
    if points.ndim!=3 or points.shape[:2]!=losses.shape or not np.isfinite(points).all():
        raise ValueError('call coordinate cardinality differs')
    declared=next((np.asarray(a[key]) for key in ('pool','points','trial') if key in a),None)
    if declared is None:raise ValueError('declared trial coordinates absent')
    batch=points.shape[1]
    if (batch not in (4,8) or declared.shape!=(len(a['loss']),points.shape[-1])
            or not len(declared) or n!=(len(declared)+batch-1)//batch):
        raise ValueError('requested call coordinate cardinality differs')
    expected=[]
    for offset in range(0,len(declared),batch):
        part=declared[offset:offset+batch]
        expected.append(np.concatenate((part,np.repeat(part[-1:],batch-len(part),axis=0))))
    if not np.array_equal(points,np.asarray(expected)):
        raise ValueError('call coordinates differ from declared trial or padding')
    for start,stamp,loss,feasible in zip(starts,seconds,losses,flags):
        raw=raws.get(int(start))
        if raw is None or int(start)!=start or float(stamp)!=raw['seconds']:
            raise ValueError('call offset/time differs')
        raw_loss=np.asarray([np.nan if v is None else float(v) for v in raw['losses']],dtype=float)
        if not np.array_equal(loss,raw_loss,equal_nan=True) or not np.array_equal(feasible,raw['feasible']):
            raise ValueError('call loss/feasibility differs')
    length=len(a['loss'])
    if (length>losses.size or not np.array_equal(a['loss'],losses.reshape(-1)[:length],equal_nan=True)
            or not np.array_equal(a['flags'],flags.reshape(-1)[:length])):
        raise ValueError('measured trial differs from raw')


def mechanism(root,output,assignment,result):
    import numpy as np
    from lab.trust_basin_method.policy import (new_state,proposal,advance,healthy,
        renewal_targets,renew,initial_selection,direction_models,LIMIT)
    directory=Path(output)/'method-state';report=read(directory/'summary.json')
    if (report!=result['method_evidence'] or report['source']!=result['execution_fork']
            or report['method']!='MTB' or not report['mechanism_executed']
            or report['qualification']!=assignment['qualification']
            or report['initial_screen']!=1024 or report['chains']!=16 or report['memory']!=6
            or sha(directory/'final.npz')!=report['final_state_sha256']):
        raise ValueError('own method source, policy or completed evidence differs')
    for name,expected in report['source']['files'].items():
        if Path(name).is_absolute() or '..' in Path(name).parts or sha(Path(root)/'repo/lab'/name)!=expected:
            raise ValueError('own method source differs')
    trace=read(Path(output)/'trace.json')['trace'];raws={};offset=1
    for raw in trace:raws[offset]=raw;offset+=len(raw['losses'])
    keys=('x','loss','gradient','s','y','count','radius','failures','age')
    def state(a,prefix):return {k:a[prefix+k].copy() for k in keys}
    def states(actual,expected,label):
        for key in keys:numeric(actual[key],expected[key],label+' '+key)
    def calls(a):
        checked_calls(a,raws)
    initial_pool=initial_order=prior=None;last_step=None;last_kind=None
    local=renewals=continuations=accepted=curvature=curvature_continued=0
    for row in report['transitions']:
        path=directory/row['file']
        if Path(row['file']).name!=row['file'] or sha(path)!=row['sha256']:
            raise ValueError('own transition hash differs')
        with np.load(path,allow_pickle=False) as a:
            calls(a)
            if row['step']==-3:
                initial_pool=a['pool'].copy()
                initial_order=np.argsort(np.where(a['flags']&np.isfinite(a['loss']),a['loss'],np.inf),kind='stable')
                if not np.array_equal(initial_order[:64],a['selected']):raise ValueError('initial screening differs')
                initial_best=float(np.min(a['loss'][a['flags']&np.isfinite(a['loss'])]))
                if initial_best!=float(a['initial_best']) or initial_best!=report['initial_best']:
                    raise ValueError('initial donor score differs')
                continue
            if row['step']==-4:
                numeric(a['points'],initial_pool[initial_order[:64]],'shortlist')
                chosen=initial_selection(a['points'],a['loss'],a['gradient'],a['flags'])
                if not np.array_equal(chosen,a['chosen']) or len(chosen)!=16:
                    raise ValueError('healthy initial selection differs')
                prior=new_state(a['points'][chosen],a['loss'][chosen],a['gradient'][chosen])
                states(state(a,'after_'),prior,'initial state');last_step=-1;last_kind='local'
                continue
            before=state(a,'before_');kind=str(a['kind'])
            if (not np.isfinite(before['x']).all() or np.any(abs(before['x'])>LIMIT)
                    or not healthy(before['loss'],before['gradient'],np.ones(16,bool)).all()):
                raise ValueError('unhealthy accepted parent state')
            consecutive=prior is not None and ((kind=='local' and row['step']==last_step+1)
                or (kind=='renewal' and row['step']==last_step)
                or (kind=='local' and last_kind=='renewal' and row['step']==last_step+1))
            if consecutive:
                # Copied accepted positions, gradients and state must be exact.
                for key in keys:
                    if not np.array_equal(before[key],prior[key],equal_nan=True):
                        raise ValueError('copied parent continuation differs')
                continuations+=1
            if kind=='local':
                numeric(a['trial'],proposal(before),'bounded quasi-Newton proposal')
                after,keep,pairs=advance(before,a['trial'],a['loss'],a['gradient'],a['flags'])
                if not np.array_equal(keep,a['accepted']) or not np.array_equal(pairs,a['curvature']):
                    raise ValueError('exact measured acceptance or curvature decision differs')
                local+=1;accepted+=int(keep.sum());curvature+=int(pairs.sum())
                curvature_continued+=int((keep & (before['count']>0) & ~direction_models(before)[1]).sum())
                for key in ('x','loss','gradient'):
                    if not np.array_equal(state(a,'after_')[key][~keep],before[key][~keep]):
                        raise ValueError('rejected trial changed accepted basin')
            elif kind=='renewal':
                if not np.array_equal(a['targets'],renewal_targets(before)):
                    raise ValueError('renewal target differs')
                rng=np.random.default_rng();rng.bit_generator.state=json.loads(str(a['rng_state']))
                from lab.block_basin_method.space import Space
                groups=Space(result['identity']['bounds'],result['identity']['optimization_pairs']).groups
                points=[];incumbent=before['x'][int(np.argmin(before['loss']))]
                for i in range(len(a['targets'])):
                    number=int(a['renewal_number'])+i
                    if number%2==0:
                        point=initial_pool[initial_order[(16+number//2)%len(initial_order)]].copy()
                        point+=rng.normal(0,.1,len(point))
                    else:
                        point=incumbent.copy();group=groups[int(rng.integers(len(groups)))]
                        point[group]+=rng.normal(0,.5,len(group))
                    points.append(np.clip(point,-LIMIT,LIMIT))
                numeric(a['points'],points,'declared renewal proposal')
                after,valid=renew(before,a['targets'],a['points'],a['loss'],a['gradient'],a['flags'])
                if not np.array_equal(valid,a['accepted']):raise ValueError('renewal health decision differs')
                renewals+=1
            else:raise ValueError('unknown own transition kind')
            states(state(a,'after_'),after,'measured next state')
            prior=state(a,'after_');last_step=row['step'];last_kind=kind
    if local<2 or continuations<1:raise ValueError('measured next-state continuation absent')
    if assignment['qualification']:
        if (accepted!=report['accepted_steps'] or curvature!=report['curvature_pairs']
                or curvature_continued!=report['curvature_continued_steps']):
            raise ValueError('dense qualification counters differ from retained transitions')
        if (not report['qualification_productive'] or not accepted or not curvature or not curvature_continued
                or initial_best-result['endpoint']['score']<=1e-6*max(1.,abs(initial_best))):
            raise ValueError('qualification did not demonstrate productive finite-gradient search')
    with np.load(directory/'final.npz',allow_pickle=False) as a:
        final=state(a,'state_')
        if not healthy(final['loss'],final['gradient'],np.ones(16,bool)).all():
            raise ValueError('final accepted state contains invalid derivative')
        if 'last_trial' in a.files:
            calls({k.removeprefix('last_'):a[k] for k in a.files if k.startswith('last_')})
            before=state(a,'last_before_')
            expected,keep,pairs=advance(before,a['last_trial'],a['last_loss'],a['last_gradient'],a['last_flags'])
            states(final,expected,'final measured update')
        elif prior is not None:states(final,prior,'final renewal')
        if (a['best_point'].shape!=final['x'].shape[1:] or not np.isfinite(a['best_point']).all()
                or np.any(abs(a['best_point'])>LIMIT)):
            raise ValueError('final global point differs from finite coordinate contract')
        best=np.inf;best_at=-1
        for start,raw in raws.items():
            if raw['seconds']>assignment['stop_seconds']:continue
            for i,(loss,flag) in enumerate(zip(raw['losses'],raw['feasible'])):
                if flag and loss is not None and np.isfinite(float(loss)) and float(loss)<best:best=float(loss);best_at=start+i
        if float(a['best_loss'])!=best or int(a['best_eval_count'])!=best_at:
            raise ValueError('global incumbent does not match exact raw')
        start=int(a['best_call_start']);index=best_at-start
        calls(dict(call_start=np.asarray([start]),call_seconds=a['best_call_seconds'].reshape(1),
            call_loss=a['best_call_loss'][None,:],call_flags=a['best_call_flags'][None,:],
            call_points=a['best_call_points'][None,:,:],points=a['best_call_points'],
            loss=a['best_call_loss'],flags=a['best_call_flags']))
        if (not 0<=index<len(a['best_call_loss']) or float(a['best_call_loss'][index])!=best
                or not a['best_call_flags'][index]
                or a['best_call_points'].shape!=(len(a['best_call_loss']),len(a['best_point']))
                or not np.array_equal(a['best_point'],a['best_call_points'][index])):
            raise ValueError('winning coordinate does not match measured raw-call incumbent')
    return dict(local_updates_replayed=local,renewal_batches_replayed=renewals,
        copied_continuations_exact=continuations,retained_accepted_steps=accepted,
        retained_curvature_pairs=curvature,raw_and_decisions='exact',
        floating_arithmetic='exact same-runtime replay; other-runtime closure requires independent validation',
        retained_curvature_continued_steps=curvature_continued,
        qualification_productive=report['qualification_productive'],objective_evaluations=0,
        scope='Dense qualification; first32 and every32 scientific local steps; all renewals; final state.')


def validate(root,assignment_path,output=None):
    receipt=endpoint_validation(root,assignment_path,output);assignment=read(assignment_path)
    if assignment['method']!='MTB':raise ValueError('own validator received another method')
    output=Path(root)/'results'/assignment['arm'] if output is None else Path(output)
    receipt['mechanism']=mechanism(root,output,assignment,read(output/'result.json'))
    return receipt


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--assignment',type=Path,required=True);parser.add_argument('--output',type=Path)
    args=parser.parse_args();print(json.dumps(validate(args.root,args.assignment,args.output),allow_nan=False))

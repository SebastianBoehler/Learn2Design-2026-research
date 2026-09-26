"""Joint empirical proposals and sixteen uninterrupted, quiet Adam chains."""
import json
import numpy as np
from lab.public_reference.screen_audit import retain
from . import donor_prior

SECONDS = 14400.


def select(candidates, merits):
    if candidates.shape[0] != 1024 or merits.shape != (1024,) or not np.isfinite(candidates).all():
        raise ValueError('invalid joint screen')
    if np.isfinite(merits).sum() < 16:
        raise ValueError('fewer than sixteen finite screen points')
    order = np.argsort(merits, kind='stable')
    chosen = order[:8].tolist()
    pool = order[np.isfinite(merits[order])][8:136]
    unit = 1./(1.+np.exp(-np.clip(candidates, -700, 700)))
    for _ in range(8):
        available = [int(i) for i in pool if i not in chosen]
        distances = [min(float(np.mean((unit[i]-unit[j])**2)) for j in chosen) for i in available]
        chosen.append(available[int(np.argmax(distances))])
    return np.array(chosen, dtype=np.int64)


def initialize(obj, assets_path, directory, row, proposal_seed):
    if obj.eval_count != 0 or obj.problem_spec['params'].get('size') != 3:
        raise ValueError('JOINT requires an unscored size3 context')
    bank = donor_prior.load(assets_path)
    candidates, arrays, audit = donor_prior.generate(bank,
        obj.problem_spec['params']['topology'], obj.bounds, obj.optimization_pairs,
        proposal_seed, row.get('donor_excluded_topologies', ()))
    row['joint_prior'] = audit
    row['joint_proposals'] = retain(directory/'joint-proposals.npz', arrays)
    obj.set_space_mode(True)
    obj.warmup_vmap_value_aux(batch_size=8)
    obj.warmup_vmap_value_and_grad_aux(batch_size=4)
    if obj.eval_count != 0:
        raise ValueError('joint warmup scored an evaluation')
    obj.start_logging()
    losses, feasible, penalties, seconds = [], [], [], []
    for offset in range(0, 1024, 8):
        if obj.budget_exceeded:
            raise ValueError('joint screen exhausted budget')
        before = obj.eval_count
        loss, aux = obj.vmap_value_aux(candidates[offset:offset+8])
        loss, flag, penalty = np.asarray(loss), np.asarray(aux['is_feasible']), np.asarray(aux['penalty'])
        if obj.eval_count-before != 8 or loss.shape != (8,) or flag.shape != (8,) or penalty.shape != (8,):
            raise ValueError('joint screen logging differs')
        losses.extend(loss); feasible.extend(flag); penalties.extend(penalty)
        seconds.extend([float(obj.time_steps[-1])]*8)
    losses, feasible, penalties = np.array(losses), np.array(feasible, bool), np.array(penalties)
    merits = np.where(feasible, losses, 1000.+penalties)
    merits = np.where(np.isfinite(losses) & np.isfinite(merits), merits, np.inf)
    selected = select(candidates, merits)
    row['initial_screen'] = retain(directory/'initial-screen.npz', dict(candidates=candidates,
        merits=merits, losses=losses, feasible=feasible, penalties=penalties,
        seconds=np.array(seconds), selected=selected))
    return candidates[selected].copy(), candidates, merits


def update(x, m, v, age, gradient, seconds):
    g = np.asarray(gradient, dtype=float)
    if g.shape != x.shape or not np.isfinite(g).all() or not 0 <= seconds < SECONDS:
        raise ValueError('invalid quiet Adam gradient or clock')
    age += 1
    m = .9*m + .1*g
    v = .999*v + .001*g*g
    rate = .2-.18*seconds/SECONDS
    x = x-rate*(m/(1.-.9**age))/(np.sqrt(v/(1.-.999**age))+1e-8)
    if not all(np.isfinite(a).all() for a in (x,m,v)):
        raise ValueError('nonfinite quiet Adam state')
    return x,m,v,age


def run(evaluator, starts, candidates, merits, rng):
    del candidates, merits, rng
    x = np.asarray(starts, dtype=float).copy()
    if x.ndim != 2 or len(x) != 16 or not np.isfinite(x).all():
        raise ValueError('JOINT requires sixteen finite starts')
    m, v, age, waves = np.zeros_like(x), np.zeros_like(x), 0, 0
    evaluator.record('joint_start', nominal_seconds=SECONDS, beta1=.9, beta2=.999,
        noise=0., protected_chains=16, initial=evaluator.retain('joint-initial', dict(x=x)))
    try:
        while not evaluator.exhausted and evaluator.elapsed < SECONDS:
            result = evaluator.evaluate(x.copy(), gradients=True)
            seconds = float(evaluator.elapsed)
            waves += 1
            advance = seconds < SECONDS and not evaluator.exhausted
            evaluator.record('joint_evaluate', wave=waves, update_seconds=seconds, advance=advance)
            if not advance:
                break
            x,m,v,age = update(x,m,v,age,result.grad,seconds)
    finally:
        evaluator.record('joint_finish', waves=waves, updates=age,
            retained=evaluator.retain('joint-final', dict(x=x,m=m,v=v,age=np.array(age))))


def validate(directory, row):
    """Replay every available evaluation point, exact gradient and update clock."""
    events = [json.loads(line) for line in (directory/'events.jsonl').read_text().splitlines()]
    events = [e for e in events if e['event'].startswith('joint_')]
    if not events or events[0]['event'] != 'joint_start' or events[-1]['event'] != 'joint_finish':
        raise ValueError('joint event boundaries missing')
    start = events[0]
    if any(start[k] != v for k,v in dict(nominal_seconds=SECONDS,beta1=.9,beta2=.999,noise=0.,protected_chains=16).items()):
        raise ValueError('joint policy configuration differs')
    with np.load(directory/'joint-proposals.npz', allow_pickle=False) as proposals:
        candidates = proposals['candidates'].copy()
        u = np.clip(proposals['unit_before_jitter'],1e-6,1-1e-6)
        np.testing.assert_array_equal(candidates,np.log(u/(1-u))+proposals['jitter'])
        if np.any(proposals['source_rows'][:768] < 0) or np.any(proposals['source_rows'][768:] != -1):
            raise ValueError('joint proposal origin counts differ')
        if not proposals['matched'][:768].any(axis=1).all() or proposals['matched'][768:].any():
            raise ValueError('joint role mapping missing')
    with np.load(directory/'initial-screen.npz', allow_pickle=False) as screen:
        np.testing.assert_array_equal(candidates,screen['candidates'])
        merit=np.where(screen['feasible'],screen['losses'],1000.+screen['penalties'])
        merit=np.where(np.isfinite(screen['losses']) & np.isfinite(merit),merit,np.inf)
        np.testing.assert_array_equal(merit,screen['merits'])
        selected=select(candidates,merit)
        np.testing.assert_array_equal(selected,screen['selected'])
        x=candidates[selected].copy()
    with np.load(directory/'selected-starts.npz',allow_pickle=False) as saved:
        np.testing.assert_array_equal(x,saved['candidates'])
    with np.load(directory/'joint-initial.npz',allow_pickle=False) as saved:
        np.testing.assert_array_equal(x,saved['x'])
    m,v,age = np.zeros_like(x),np.zeros_like(x),0
    evaluations = iter(events[1:-1])
    wave, chunks, parts = 0,0,[]
    previous_seconds = float(start['seconds'])
    for item in row['search_evidence']['evaluation_shards']:
        with np.load(directory/item['file'],allow_pickle=False) as data:
            if len(data['loss']) % 4:
                raise ValueError('joint partial compiled batch')
            for offset in range(0,len(data['loss']),4):
                p={k:data[k][offset:offset+4].copy() for k in data.files}
                np.testing.assert_array_equal(x[4*chunks:4*chunks+4],p['points'])
                if not p['gradient_call'].all() or not p['requested'].all() or not np.all(p['request_id']==wave+1):
                    raise ValueError('joint gradient request differs')
                chunks += 1; parts.append(p)
                if chunks < 4:
                    continue
                event=next(evaluations,None); wave+=1
                if event is None or event['event']!='joint_evaluate' or event['wave']!=wave:
                    raise ValueError('joint complete-wave event missing')
                seconds=float(event['update_seconds'])
                if not previous_seconds <= seconds <= event['seconds'] or seconds < max(p['seconds'].max() for p in parts):
                    raise ValueError('joint update clock differs')
                previous_seconds=seconds
                if event['advance']:
                    x,m,v,age=update(x,m,v,age,np.concatenate([p['grad'] for p in parts]),seconds)
                chunks,parts=0,[]
    if next(evaluations,None) is not None or wave!=events[-1]['waves'] or age!=events[-1]['updates']:
        raise ValueError('joint event count differs')
    with np.load(directory/'joint-final.npz',allow_pickle=False) as saved:
        for key,value in dict(x=x,m=m,v=v,age=np.array(age)).items():
            np.testing.assert_array_equal(value,saved[key])
    return dict(waves=wave,updates=age,partial_final_chunks=chunks,
                replay='every_retained_point_gradient_and_quiet_update',
                grouping=row['joint_prior']['scope'])

"""Own frozen exact endpoint and persistent differential/Adam state replay."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.final_round_campaign.validation import validate as endpoint_validation,read,sha


def mechanism(root,output,assignment,result):
    import numpy as np
    from lab.gradient_de_method.policy import Space,update,proposals,select,merit
    directory = Path(output)/'method-state'
    report = read(directory/'summary.json')
    if (report!=result['method_evidence'] or report['method']!='GADE'
            or report['source']!=result['execution_fork'] or report['qualification']!=assignment['qualification']
            or not report['mechanism_executed'] or report['gradient_calls']<=0
            or report['parent_steps_per_generation']!=64 or report['child_steps_per_generation']!=16
            or report['children_per_generation']!=4
            or sha(directory/'final.npz')!=report['final_state_sha256']):
        raise ValueError('GADE source, execution or final state differs')
    for name,expected in report['source']['files'].items():
        path = Path(root)/'repo/lab'/name
        if '..' in Path(name).parts or Path(name).is_absolute() or sha(path)!=expected:
            raise ValueError('own method dependency differs')
    space = Space(result['identity']['bounds'],result['identity']['optimization_pairs'])
    trace = read(Path(output)/'trace.json')['trace']
    starts = {}; offset = 1
    for raw in trace:
        starts[offset] = raw; offset += len(raw['losses'])
    keys = ('x','m','v','age')
    local = proposed = closed = refined = continued = admissions = 0
    prior_parent = prior_child = pending = None
    parent_index = child_index = None; parent_generation = child_generation = None

    def state(a,prefix): return {key:a[prefix+key].copy() for key in keys}
    def equal(actual,expected,label):
        if any(not np.array_equal(actual[key],expected[key],equal_nan=True) for key in keys):
            raise ValueError(label)
    def calls(a,loss_key=None,flags_key=None):
        for start,seconds,loss,flags in zip(a['call_start'],a['call_seconds'],a['call_loss'],a['call_raw_flags']):
            raw = starts.get(int(start))
            if raw is None or len(raw['losses'])!=len(loss) or raw['seconds']!=float(seconds):
                raise ValueError('measured call lacks exact Objective raw reference')
            raw_loss = np.asarray([np.nan if x is None else x for x in raw['losses']],dtype=float)
            if not np.array_equal(loss,raw_loss,equal_nan=True) or not np.array_equal(flags,raw['feasible']):
                raise ValueError('measured loss or feasibility differs from Objective raw')
        if loss_key is not None:
            length = len(a[loss_key])
            if (not np.array_equal(a[loss_key],a['call_loss'].reshape(-1)[:length],equal_nan=True)
                    or not np.array_equal(a[flags_key],a['call_flags'].reshape(-1)[:length])):
                raise ValueError('retained measured arrays differ from admitted calls')

    for row in report['transitions']:
        path = directory/row['file']
        if Path(row['file']).name!=row['file'] or sha(path)!=row['sha256']:
            raise ValueError('transition hash differs')
        with np.load(path,allow_pickle=False) as a:
            if row['step']==-3:
                calls(a,'initial_loss','initial_flags')
                if not np.array_equal(merit(a['initial_loss'],a['initial_flags'],a['initial_violation']),a['initial_scores']):
                    raise ValueError('initial measured merit differs')
                order = np.argsort(a['initial_scores'],kind='stable'); chosen = [int(order[0])]
                while len(chosen)<16:
                    available = [int(i) for i in order[:32] if i not in chosen]
                    distance = [min(np.linalg.norm(a['pool'][i]-a['pool'][j]) for j in chosen) for i in available]
                    chosen.append(available[int(np.argmax(distance))])
                if not np.array_equal(chosen,a['selected']): raise ValueError('initial diverse selection differs')
                prior_parent = state(a,'parent_')
                if (not np.array_equal(prior_parent['x'],a['pool'][chosen])
                        or np.any(prior_parent['m']) or np.any(prior_parent['v']) or np.any(prior_parent['age'])):
                    raise ValueError('initial parent state differs')
                continue
            if row['step']==-1:
                rng = np.random.default_rng(); rng.bit_generator.state = json.loads(str(a['rng_state']))
                values = proposals(a['parent_best_x'],a['parent_scores'],space.groups,rng)
                for value,key in zip(values,('targets','points','donors','masks','incumbent')):
                    if not np.array_equal(value,a[key]): raise ValueError('differential proposal differs')
                if int(a['incumbent']) in a['targets']: raise ValueError('incumbent displaced')
                pending = state(a,'parent_'); pending_scores = a['parent_scores'].copy()
                if prior_parent is not None: equal(pending,prior_parent,'parent state changed before proposal')
                prior_child = dict(x=a['points'].copy(),m=np.zeros_like(a['points']),
                    v=np.zeros_like(a['points']),age=np.zeros(len(a['points']),dtype=np.int64))
                child_index = None; child_generation = int(a['generation']); proposed += 1
                child_saved = {key:value.copy() for key,value in prior_child.items()}
                child_saved_scores = np.full(4,np.inf)
                continue
            if row['step']==-2:
                if pending is None: raise ValueError('selection has no proposal')
                parent = state(a,'parent_'); child = state(a,'child_best_')
                calls(a,'final_loss','final_flags')
                equal(parent,pending,'parent changed during child refinement')
                if not np.array_equal(pending_scores,a['parent_scores']): raise ValueError('paused parent score changed')
                if not np.array_equal(merit(a['final_loss'],a['final_flags'],a['final_violation']),a['final_measured']):
                    raise ValueError('final measured child merit differs')
                equal(state(a,'prior_child_best_'),child_saved,'child best history changed before final evaluation')
                if not np.array_equal(a['prior_child_scores'],child_saved_scores):
                    raise ValueError('child best scores changed before final evaluation')
                current = state(a,'child_')
                equal(current,prior_child,'final child did not follow its last update')
                improving = a['final_measured']<child_saved_scores
                for key in child_saved: child_saved[key][improving] = current[key][improving]
                child_saved_scores[improving] = a['final_measured'][improving]
                equal(child,child_saved,'measured best child state differs')
                if (not np.array_equal(a['child_scores'],child_saved_scores)
                        or not np.array_equal(a['final_improving'],improving)):
                    raise ValueError('measured best child score differs')
                after,scores,keep = select(parent,child,a['targets'],a['parent_scores'],a['child_scores'])
                equal(after,state(a,'after_'),'selected complete state differs')
                if not np.array_equal(scores,a['after_scores']) or not np.array_equal(keep,a['accepted']):
                    raise ValueError('measured child admission differs')
                if np.any(child['age']>16): raise ValueError('child correction age differs')
                prior_parent = after; pending = None; parent_index = None
                parent_generation = int(a['generation'])+1; closed += 1
                admissions += int(keep.sum())
                continue
            kind = str(a['kind']); index = int(a['index']); generation = row['step']
            before = state(a,'before_')
            calls(a,'loss','flags')
            if (not np.isfinite(before['x']).all() or np.any(before['x']<0) or np.any(before['x']>1)
                    or np.any(before['age']<0)):
                raise ValueError('bounded finite state or counter differs')
            if not np.array_equal(space.gradient(before['x'],a['physical_gradient']),a['gradient'],equal_nan=True):
                raise ValueError('physical-to-chart gradient differs')
            measured = merit(a['loss'],a['flags'],a['violation'])
            if not np.array_equal(measured,a['measured']): raise ValueError('measured merit differs')
            after = dict(zip(keys,update(**before,gradient=a['gradient'],progress=float(a['progress']))))
            equal(after,state(a,'after_'),'Adam update or trajectory age differs')
            if kind=='parent':
                if prior_parent is not None and (index==0 or (generation==parent_generation and index==parent_index+1)):
                    equal(before,prior_parent,'persistent parent continuation differs'); continued += 1
                prior_parent = after; parent_index = index; parent_generation = generation
            elif kind=='child':
                if prior_child is not None and (index==0 or index==child_index+1):
                    equal(before,prior_child,'child refinement continuation differs')
                improving = measured<child_saved_scores
                for key in child_saved: child_saved[key][improving] = before[key][improving]
                child_saved_scores[improving] = measured[improving]
                equal(state(a,'best_'),child_saved,'recorded child best state differs')
                if (not np.array_equal(a['best_scores'],child_saved_scores)
                        or not np.array_equal(a['best_improved'],improving)):
                    raise ValueError('recorded child best score differs')
                prior_child = after; child_index = index; refined += 1
            else: raise ValueError('unknown continuation kind')
            local += 1
    if (not proposed or not closed or refined<16 or continued<2
            or closed!=report['generations'] or proposed*4!=report['proposals']
            or admissions!=report['admissions']
            or bool(pending is not None)!=report['pending_challengers']):
        raise ValueError('differential generation and next-generation continuation not exercised')
    with np.load(directory/'final.npz',allow_pickle=False) as a:
        final = state(a,'parent_')
        if not np.isfinite(final['x']).all() or np.any(final['age']<0):
            raise ValueError('final parent state differs')
        if report['final_stage']=='children' and pending is not None:
            equal(final,pending,'final paused parents differ')
        if report['final_stage']=='parents':
            before = state(a,'last_parent_before_')
            expected = dict(zip(keys,update(**before,gradient=a['last_parent_gradient'],
                                          progress=float(a['last_parent_progress']))))
            equal(final,expected,'final complete parent step differs')
            calls({key.removeprefix('last_parent_'):a[key] for key in a.files if key.startswith('last_parent_call_')})
        best = np.inf; best_start = None
        for start,raw in starts.items():
            if raw['seconds']>assignment.get('stop_seconds',14400): continue
            for index,(loss,flag) in enumerate(zip(raw['losses'],raw['feasible'])):
                numeric = np.nan if loss is None else float(loss)
                if flag and np.isfinite(numeric) and numeric<best:
                    best=numeric; best_start=start+index
        if (float(a['best_loss'])!=best or int(a['best_eval_count'])!=best_start
                or a['best_point'].shape!=(len(space.lower),)
                or not np.isfinite(a['best_point']).all()
                or np.any(a['best_point']<0) or np.any(a['best_point']>1)):
            raise ValueError('final incumbent differs from exact timely feasible raw score')
    return dict(verified_local_transitions=local,verified_proposal_batches=proposed,
        verified_selection_batches=closed,verified_child_updates=refined,
        verified_parent_continuations=continued,admissions=report['admissions'],
        gradient_calls=report['gradient_calls'],objective_evaluations=0,component_causality=False)


def validate(root,assignment_path,output=None):
    receipt = endpoint_validation(root,assignment_path,output)
    assignment = read(assignment_path)
    if assignment['method']!='GADE': raise ValueError('own validator received another method')
    output = Path(root)/'results'/assignment['arm'] if output is None else Path(output)
    receipt['mechanism'] = mechanism(root,output,assignment,read(output/'result.json'))
    return receipt


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True); parser.add_argument('--assignment',type=Path,required=True)
    parser.add_argument('--output',type=Path)
    args = parser.parse_args(); print(json.dumps(validate(args.root,args.assignment,args.output),allow_nan=False))

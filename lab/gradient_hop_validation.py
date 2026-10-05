"""Own frozen endpoint, conjugate-direction, line-search and hop replay."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.final_round_campaign.validation import validate as endpoint_validation,read,sha


def mechanism(root,output,assignment,result):
    import numpy as np
    from lab.gradient_hop_method.policy import Space,directions,acceptable,merit,hop
    directory = Path(output)/'method-state'
    report = read(directory/'summary.json')
    if (report!=result['method_evidence'] or report['method']!='GHB'
            or report['source']!=result['execution_fork'] or report['qualification']!=assignment['qualification']
            or not report['mechanism_executed'] or report['gradient_calls']<=0
            or report['adam_steps']!=0 or sha(directory/'final.npz')!=report['final_state_sha256']):
        raise ValueError('gradient-hop source, execution or final state differs')
    for name,expected in report['source']['files'].items():
        path = Path(root)/'repo/lab'/name
        if '..' in Path(name).parts or Path(name).is_absolute() or sha(path)!=expected:
            raise ValueError('own method dependency differs')
    space = Space(result['identity']['bounds'],result['identity']['optimization_pairs'])
    local = proposed = refined = accepted = closed = 0
    prior = parent = None; previous_step = None; continuation = False; hop_slot = -1
    for row in report['transitions']:
        path = directory/row['file']
        if Path(row['file']).name!=row['file'] or sha(path)!=row['sha256']:
            raise ValueError('transition hash differs')
        with np.load(path,allow_pickle=False) as a:
            if row['step']==-1:
                rng = np.random.default_rng(); rng.bit_generator.state = json.loads(str(a['rng_state']))
                reproduced = hop(a['population'],a['scores'],space.groups,int(a['serial']),rng)
                for value,key in zip(reproduced,('slot','incumbent','donor','block','radius','candidate')):
                    if not np.array_equal(value,a[key]): raise ValueError('component hop differs')
                hop_slot = int(a['slot'])
                if hop_slot==int(a['incumbent']): raise ValueError('hop displaced incumbent')
                parent = (a['population'][hop_slot].copy(),float(a['scores'][hop_slot]))
                prior = a['population'].copy(); prior[hop_slot] = a['candidate']; proposed += 1
                continue
            if row['step']==-2:
                slot = int(a['slot']); admit = bool(a['scores'][slot]<a['parent_score'])
                if (parent is None or slot!=hop_slot or int(a['age'])!=32
                        or not np.array_equal(parent[0],a['parent_point']) or parent[1]!=float(a['parent_score'])
                        or admit!=bool(a['admit'])):
                    raise ValueError('refined hop admission or preserved parent differs')
                prior = a['population'].copy()
                if not admit: prior[slot] = a['parent_point']
                hop_slot = -1; closed += 1; continue
            if (not np.isfinite(a['before']).all() or np.any(a['before']<0) or np.any(a['before']>1)):
                raise ValueError('bounded chart differs')
            d,g,beta = directions(a['before'],a['gradient'],a['previous_gradient'],a['previous_direction'],a['reset'])
            if not np.array_equal(space.gradient(a['before'],a['physical_gradient']),a['gradient'],equal_nan=True):
                raise ValueError('physical-to-chart exact gradient differs')
            for value,key in ((d,'direction'),(g,'projected'),(beta,'beta')):
                if not np.array_equal(value,a[key],equal_nan=True): raise ValueError('conjugate direction differs')
            if not np.array_equal(merit(a['loss'],a['flags'],a['violation']),a['score']):
                raise ValueError('measured parent merit differs')
            after = a['before'].copy(); loss = a['loss'].copy(); scores = a['score'].copy()
            moved = np.zeros(len(after),bool)
            for index,trial in enumerate(a['trials']):
                expected = np.clip(a['before']+2.**-index*d,0,1); expected[moved] = after[moved]
                if not np.array_equal(expected,trial): raise ValueError('backtracking proposal differs')
                score = merit(a['trial_loss'][index],a['trial_flags'][index],a['trial_violation'][index])
                if not np.array_equal(score,a['trial_score'][index]): raise ValueError('measured trial merit differs')
                keep = acceptable(a['loss'],a['score'],a['gradient'],trial-a['before'],a['trial_loss'][index],score)&~moved
                if not np.array_equal(keep,a['trial_keep'][index]): raise ValueError('line-search acceptance differs')
                after[keep] = trial[keep]; loss[keep] = a['trial_loss'][index][keep]; scores[keep] = score[keep]
                moved |= keep
            for value,key in ((after,'after'),(loss,'after_loss'),(scores,'after_score'),(moved,'moved')):
                if not np.array_equal(value,a[key],equal_nan=True): raise ValueError('measured local update differs')
            if prior is not None and previous_step is not None and row['step']==previous_step+1:
                if not np.array_equal(prior,a['before']): raise ValueError('selected trajectory did not continue')
                if accepted: continuation = True
            if int(a['hop_slot'])>=0: refined += 1
            prior = after.copy(); previous_step = row['step']; local += 1; accepted += int(moved.sum())
    if local<2 or not accepted or not continuation or not proposed or refined<2:
        raise ValueError('measured improving gradient and hop refinement not exercised')
    with np.load(directory/'final.npz',allow_pickle=False) as a:
        if (not np.isfinite(a['population']).all() or np.any(a['population']<0)
                or np.any(a['population']>1) or len(a['hop_closures'])!=report['hop_proposals']-(int(a['pending_slot'])>=0)):
            raise ValueError('final bounded state or hop closure count differs')
    return dict(verified_local_transitions=local,verified_hop_proposals=proposed,
        verified_hop_closures=closed,verified_refinement_updates=refined,
        accepted_moves=report['accepted_moves'],gradient_calls=report['gradient_calls'],
        hop_admissions=report['hop_admissions'],objective_evaluations=0,component_causality=False)


def validate(root,assignment_path,output=None):
    receipt = endpoint_validation(root,assignment_path,output)
    assignment = read(assignment_path)
    if assignment['method']!='GHB': raise ValueError('own validator received another method')
    output = Path(root)/'results'/assignment['arm'] if output is None else Path(output)
    receipt['mechanism'] = mechanism(root,output,assignment,read(output/'result.json'))
    return receipt


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True); parser.add_argument('--assignment',type=Path,required=True)
    parser.add_argument('--output',type=Path)
    args = parser.parse_args(); print(json.dumps(validate(args.root,args.assignment,args.output),allow_nan=False))

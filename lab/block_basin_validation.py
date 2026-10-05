"""Own frozen endpoint and exact measured block-selection replay; no Objective calls."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.final_round_campaign.validation import validate as endpoint_validation,read,sha,load_file


def mechanism(root,output,assignment,result):
    import numpy as np
    directory=Path(output)/'method-state'
    report=read(directory/'summary.json')
    if (report != result.get('method_evidence') or report.get('method')!='PBS'
            or report.get('source')!=result['execution_fork']
            or report.get('qualification')!=assignment['qualification']
            or report.get('gradient_calls')!=0 or report.get('steps',0)<2
            or report.get('mechanism_executed') is not True
            or sha(directory/'final.npz')!=report['final_state_sha256']):
        raise ValueError('PBS recorded source, mechanism or final state differs')
    source=Path(root)/'repo/lab/block_basin_method'
    for name,expected in report['source']['files'].items():
        if Path(name).name!=name or sha(source/name)!=expected:
            raise ValueError('PBS own method source differs')
    policy=load_file('pbs_space',source/'space.py')
    prior=None; count=0; accepted_proven=0; continuation_proven=False; previous_step=None; previous_improved=False
    space=policy.Space(result['identity']['bounds'],result['identity']['optimization_pairs'])
    for row in report['transitions']:
        path=directory/row['file']
        if Path(row['file']).name!=row['file'] or sha(path)!=row['sha256']:
            raise ValueError('PBS transition hash differs')
        with np.load(path,allow_pickle=False) as a:
            if (not np.isfinite(a['before']).all() or not np.isfinite(a['trials']).all()
                    or np.any(a['trials']<0) or np.any(a['trials']>1)):
                raise ValueError('PBS physical chart trial left bounded domain')
            rng=np.random.default_rng(); rng.bit_generator.state=json.loads(str(a['rng_state']))
            points,blocks=space.proposals(a['before'],a['radii'],row['step'],rng)
            if not np.array_equal(points,a['trials']) or not np.array_equal(blocks,a['blocks']):
                raise ValueError('PBS public component proposal cannot reproduce')
            if not np.allclose(policy.merit(a['losses'],a['feasible'],a['violations']),a['trial_scores'],rtol=1e-14,atol=1e-15):
                raise ValueError('PBS recorded Objective merit differs')
            reproduced=policy.select(a['before'],a['scores'],a['trials'],a['trial_scores'],a['radii'],a['blocks'])
            for actual,key in zip(reproduced,('after','after_scores','after_radii','picks','improved')):
                if not np.array_equal(actual,a[key]):
                    raise ValueError('PBS measured selection/adaptation cannot reproduce')
            if prior is not None and row['step']<min(64,4*len(report['blocks'])) and not np.array_equal(prior,a['before']):
                raise ValueError('PBS selected child did not continue into next generation')
            if previous_step is not None and row['step']==previous_step+1 and previous_improved and np.array_equal(prior,a['before']):
                continuation_proven=True
            accepted_proven += int(a['improved'].sum())
            previous_improved=bool(a['improved'].any()); previous_step=row['step']; prior=a['after'].copy(); count+=1
    if not continuation_proven or not accepted_proven:
        raise ValueError('PBS measured improving child continuation was not exercised')
    if count<2 or [r['step'] for r in report['transitions'][:2]]!=[0,1]:
        raise ValueError('PBS qualification lacks measured two-step continuation')
    with np.load(directory/'final.npz',allow_pickle=False) as a:
        if (not np.isfinite(a['population']).all() or np.any(a['population']<0)
                or np.any(a['population']>1) or not np.isfinite(a['radii']).all()):
            raise ValueError('PBS final physical state differs')
        if len(a['renewals'])!=report['donor_renewals'] or np.any(a['renewals'][:,1]==a['renewals'][:,3]):
            raise ValueError('PBS renewal replaced protected incumbent')
    return dict(verified_transitions=count,steps=report['steps'],
                accepted_moves=report['accepted_moves'],donor_renewals=report['donor_renewals'],
                gradient_calls=0,component_causality=False)


def validate(root,assignment_path,output=None):
    receipt=endpoint_validation(root,assignment_path,output)
    assignment=read(assignment_path)
    if assignment['method']!='PBS': raise ValueError('own PBS validator received another method')
    output=Path(root)/'results'/assignment['arm'] if output is None else Path(output)
    receipt['mechanism']=mechanism(root,output,assignment,read(output/'result.json'))
    return receipt

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True); parser.add_argument('--assignment',type=Path,required=True)
    parser.add_argument('--output',type=Path)
    args=parser.parse_args(); print(json.dumps(validate(args.root,args.assignment,args.output),allow_nan=False))

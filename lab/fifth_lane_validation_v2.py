"""Own frozen endpoint and recorded child-continuation gate for F5."""
import argparse
import json
import math
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lab.final_round_campaign.validation import validate as endpoint_validation, read, sha


def recorded_number(value):
    value=float(value)
    return value if math.isfinite(value) else {'nonfinite_float':repr(value)}


def mechanism(output, assignment, result):
    import numpy as np
    directory = Path(output)/'method-state'
    report = result.get('method_evidence',{})
    summary = read(directory/'summary.json')
    source = result['execution_fork']
    thresholds = [30.,60.,90.,120.] if assignment['qualification'] else [1800.,5400.,9000.,12600.]
    if (report.get('method') != 'F5' or report.get('qualification') != assignment['qualification']
            or report.get('source') != source or source.get('correction_age_enabled') is not True
            or report.get('pending_next_update') is not False
            or report.get('effective_thresholds') != thresholds
            or report.get('actual_models') != 0):
        raise ValueError('F5 method/source/clock differs')
    for key in ('method','qualification','source','accepted','actual_trials','archive_evaluations',
                'events','next_updates','pending_next_update','mechanism_executed'):
        if report.get(key) != summary.get(key):
            raise ValueError('F5 final summary differs: '+key)
    trials = archives = inserted = 0
    events = report['events']
    if len(events) != report['events_attempted'] or len(events)>4:
        raise ValueError('F5 event count differs')
    for number,event in enumerate(events):
        evidence = event['evidence']
        record_path = directory/f'event-{number:02d}.json'
        array_path = directory/f'event-{number:02d}.npz'
        if (event['event'] != number or event['threshold'] != thresholds[number]
                or evidence['json'] != dict(file=record_path.name,sha256=sha(record_path))
                or evidence['npz']['file'] != array_path.name
                or evidence['npz']['sha256'] != sha(array_path)):
            raise ValueError('F5 event/array hash differs')
        record = read(record_path)
        if record['source'] != source or record['qualification'] != assignment['qualification']:
            raise ValueError('F5 event source differs')
        trials += sum(c['kind']=='direct_physical_trial' for c in record['calls'])
        archives += sum(c['kind']=='archive_reevaluation' for c in record['calls'])
        with np.load(array_path,allow_pickle=False) as arrays:
            for call in record['calls']:
                prefix=f"call_{call['call']}_"
                if (float(arrays[prefix+'loss']) != call['loss']
                        or float(arrays[prefix+'sensitivity']) != call['sensitivity']
                        or bool(arrays[prefix+'feasible']) != call['feasible']
                        or not all(np.isfinite(arrays[prefix+'power_'+g]).all()
                                   for g in ('hard','soft','detector'))):
                    raise ValueError('F5 retained actual Objective response differs')
            slots = [r['slot'] for r in record['insertions']]
            inserted += len(slots)
            if len(set(slots)) != len(slots) or len(slots)>2:
                raise ValueError('F5 repeated/excess insertion')
            keep = np.isin(np.arange(len(arrays['before_X'])),slots,invert=True)
            for key in ('X','m','v','ages','best_x','best_merit'):
                if not np.array_equal(arrays['before_'+key][keep],arrays['after_'+key][keep]):
                    raise ValueError('F5 changed an unaffected slot: '+key)
            for item in record['insertions']:
                slot,number = item['slot'],item['child_call']
                call = record['calls'][number]
                if (not call['admitted'] or not call['feasible']
                        or np.any(arrays[f'call_{number}_utilization']>1)
                        or call['loss'] != item['child_loss']
                        or item['replaced_archive_loss'] != recorded_number(arrays['before_best_merit'][slot])
                        or not item['child_loss']<float(arrays['before_best_merit'][slot])-1e-10
                        or slot in (record['incumbent_slot'],record['parent_slot'])
                        or not np.array_equal(arrays['after_X'][slot],arrays[f'call_{number}_x'])
                        or np.any(arrays['after_m'][slot]) or np.any(arrays['after_v'][slot])
                        or arrays['after_ages'][slot] != 0):
                    raise ValueError('F5 insertion did not preserve declared state/feasibility')
    updates = report['next_updates']
    insertion_events = {e['event'] for e in events if e['inserted']}
    if {u['event'] for u in updates} != insertion_events or len(updates) != len(insertion_events):
        raise ValueError('F5 inserted continuation is missing')
    for update in updates:
        path = directory/f"next-update-{update['event']:02d}.json"
        row = read(path)
        array_path = directory/row['arrays']['file']
        if (update['next_update_verified'] is not True or row['next_update_verified'] is not True
                or row['source'] != source or row['step'] != row['global_step']+1
                or sha(array_path) != row['arrays']['sha256']):
            raise ValueError('F5 next update proof differs')
        with np.load(array_path,allow_pickle=False) as arrays:
            slots = row['slots']
            g = arrays['clipped_gradient'][slots]
            controller = row['controller']
            if (np.any(np.asarray(row['correction']['values'])[slots] != 1)
                    or not np.allclose(arrays['m'][slots],(1-controller['b1'])*g,rtol=1e-12,atol=1e-14)
                    or not np.allclose(arrays['v'][slots],(1-controller['b2'])*g*g,rtol=1e-12,atol=1e-14)
                    or not np.allclose(arrays['X'][slots],np.asarray(row['points']['values'])-
                                       arrays['native_update'][slots],rtol=1e-12,atol=1e-14)):
                raise ValueError('F5 first inserted native update cannot reproduce')
    if (trials != report['actual_trials'] or archives != report['archive_evaluations']
            or inserted != report['accepted']):
        raise ValueError('F5 actual mechanism counts differ')
    if assignment['qualification'] and (not trials or not inserted or not updates
                                       or report['mechanism_executed'] is not True):
        raise ValueError('F5 qualification did not exercise active child continuation')
    return dict(actual_trials=trials,archive_evaluations=archives,inserted_children=inserted,
                verified_next_updates=len(updates),component_causality=False)


def validate(root,assignment_path,output=None):
    receipt = endpoint_validation(root,assignment_path,output)
    assignment = read(assignment_path)
    if assignment['method'] != 'F5':
        raise ValueError('F5 validator received another method')
    output = Path(root)/'results'/assignment['arm'] if output is None else Path(output)
    receipt['mechanism'] = mechanism(output,assignment,read(output/'result.json'))
    return receipt


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--assignment',type=Path,required=True)
    parser.add_argument('--output',type=Path)
    args = parser.parse_args()
    print(json.dumps(validate(args.root,args.assignment,args.output),allow_nan=False))

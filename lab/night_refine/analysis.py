"""Complete paired-case comparison; missing allocations never disappear from the report."""
import argparse
import json
from pathlib import Path
from statistics import mean
from lab.campaigns.durable_json import write_json_durable as save
from .protocol import RUN, assignment, read_decision
from .validate import validated
from .retention import hashes


def analyze(write=False):
    deployment = json.loads((RUN/'deployment.json').read_text())
    decision = read_decision(Path(deployment['local_root']), deployment['source'])
    arms, values = [], {}
    for i in range(12):
        case = assignment(i, decision['choice'])
        key = f'arm-{i}'
        row = dict(key=key, job_id=deployment['jobs'].get(key), assignment=case, status='not_retained')
        path = RUN/f'retention-{key}.json'
        if path.exists():
            receipt = json.loads(path.read_text())
            if receipt['source'] != deployment['source'] or receipt['job_id'] != row['job_id']:
                raise ValueError('analysis allocation identity differs')
            row.update(status=receipt['status'], accounting=receipt['accounting'])
            if receipt['status'] == 'validated':
                directory = Path(receipt['raw_directory'])
                if hashes(directory) != receipt['raw_files']:
                    raise ValueError('analysis raw receipt changed')
                result = validated(directory, deployment['source'], case)
                audit = result['independent_refinement']
                row.update(loss=result['loss'], spent_seconds=audit['spent_seconds'],
                           cap_overrun_seconds=audit['cap_overrun_seconds'],
                           probes=len(audit['probes']), direct_gains=[p['parent_loss']-p['global_best_after']
                           for p in audit['probes']], raw_directory=str(directory))
                values[(case['case_id'], case['method'])] = result['loss']
        arms.append(row)
    cases = sorted({a['assignment']['case_id'] for a in arms})
    methods = ['P', 'Q'] if decision['choice'] == 'coupled' else ['P']
    comparisons = {}
    for method in methods:
        pairs = [dict(case=c, s=values[c,'S'], challenger=values[c,method],
                      delta=values[c,method]-values[c,'S'])
                 for c in cases if (c,'S') in values and (c,method) in values]
        complete = len(pairs) == len(cases)
        comparisons[method] = dict(pairs=pairs, complete=complete,
            missing_cases=[c for c in cases if (c,'S') not in values or (c,method) not in values],
            equal_case_delta=mean(p['delta'] for p in pairs) if complete else None,
            stress_delta=mean(p['delta'] for p in pairs if p['case'].startswith('C'))
                if sum(p['case'].startswith('C') for p in pairs) == 2 else None,
            fresh_delta=mean(p['delta'] for p in pairs if p['case'].startswith('N'))
                if sum(p['case'].startswith('N') for p in pairs) == len(cases)-2 else None)
    result = dict(source=deployment['source'], choice=decision['choice'], arms=arms,
        validated_endpoints=len(values), expected_endpoints=12, comparisons=comparisons,
        decision='keep submission213; no automatic promotion', topology428_scored=False)
    if write:
        save(RUN/'derived/summary.json', result)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    print(json.dumps(analyze(**vars(parser.parse_args())), indent=2))

"""Read-only Sunday evidence analysis; --write explicitly refreshes derived reports."""
import argparse
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import statistics

from lab.analysis.frozen_python import run as frozen_python
from lab.probe_allocation.identity import digest_manifest
from .sunday_attempts import VALID, digest, load_attempts, read, select_logical_attempts

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / 'run_data/sunday-power'
VALIDATE = '''import json, sys
from pathlib import Path
from lab.sunday_power.protocol import read_decision
from lab.sunday_power.validate import validated
decision = read_decision(Path(sys.argv[1]), sys.argv[2])
answers = {}
for item in json.loads(sys.argv[3]):
    try:
        row = validated(Path(item['directory']), sys.argv[2], decision['assignments'][item['index']])
        answers[item['key']] = dict(loss=row['loss'], allocation=row['allocation'])
    except Exception as exc:
        answers[item['key']] = dict(error=type(exc).__name__+': '+str(exc))
print(json.dumps(answers))
'''


def mean(values):
    values = list(values)
    return statistics.fmean(values) if values else None


def summarize(arms, controls):
    """Use every validated repeat, first within case and then across four cases."""
    arms = [dict(row, attempts=[dict(a) for a in row['attempts']])
            if 'attempts' in row else dict(row) for row in arms]
    seen = set()
    for row in arms:
        key = (row['method'], row['case_id'], row['repeat'])
        if key in seen or row['case_id'] not in controls or row['method'] not in ('A', 'B'):
            raise ValueError('duplicate or unregistered method/case/repeat')
        seen.add(key)
        loss = row.get('loss') if row['status'] in VALID else None
        if loss is not None and not math.isfinite(loss):
            raise ValueError('nonfinite validated endpoint')
        if row['status'] in VALID and loss is None:
            raise ValueError('validated arm has no endpoint')
        row['loss'] = loss
        row['delta_vs_s'] = None if loss is None else loss-controls[row['case_id']]
        for attempt in row.get('attempts', []):
            value = attempt.get('loss') if attempt['status'] in VALID else None
            attempt['delta_vs_s'] = None if value is None else value-controls[row['case_id']]
    a = [r for r in arms if r['method'] == 'A']
    cases = []
    for case_id in range(4):
        rows = [r for r in a if r['case_id'] == case_id]
        valid = [r for r in rows if r['status'] in VALID]
        value = mean(r['loss'] for r in valid)
        cases.append(dict(case_id=case_id, control=controls[case_id],
            valid_repeats=[r['repeat'] for r in valid], registered_repeats=[r['repeat'] for r in rows],
            mean_loss=value, delta_vs_s=None if value is None else value-controls[case_id]))
    complete = all(c['mean_loss'] is not None for c in cases)
    aggregate = dict(complete_case_coverage=complete,
        equal_case_mean_loss=mean(c['mean_loss'] for c in cases) if complete else None,
        equal_case_mean_delta=mean(c['delta_vs_s'] for c in cases) if complete else None,
        weighting='average validated repeats within each case, then weight the four cases equally',
        incomplete_repeats=any(r['status'] not in VALID for r in a))
    panels = []
    for repeat in (0, 1):
        rows = [r for r in a if r['repeat'] == repeat and r['status'] in VALID]
        missing = sorted(set(range(4))-{r['case_id'] for r in rows})
        panels.append(dict(repeat=repeat, complete=not missing, missing_cases=missing,
            mean_loss=mean(r['loss'] for r in rows) if not missing else None,
            mean_delta_vs_s=mean(r['delta_vs_s'] for r in rows) if not missing else None))
    ready = all(p['complete'] for p in panels)
    met = ready and all(p['mean_delta_vs_s'] < 0 for p in panels) and aggregate['equal_case_mean_delta'] <= -.01
    b = [r for r in arms if r['method'] == 'B' and r['status'] in VALID]
    if any(r['case_id'] not in (2, 3) for r in b):
        raise ValueError('B is restricted to the selected stress cases')
    return dict(arms=arms, A_cases=cases, A_aggregate=aggregate, A_panels=panels,
        advancement_diagnostic=dict(status='pending' if not ready else 'met' if met else 'not_met',
            margin=-.01, both_complete_panels_favorable=all(p['mean_delta_vs_s'] < 0 for p in panels) if ready else None,
            submission_authorized=False, scope='Development diagnostic only; no promotion or hidden-rank claim'),
        B_stress=dict(valid_cases=[r['case_id'] for r in b], complete_pair={r['case_id'] for r in b} == {2, 3},
            mean_delta_vs_s=mean(r['delta_vs_s'] for r in b) if {r['case_id'] for r in b} == {2, 3} else None,
            scope='Selected historical benefit/harm cases 2/3; never submission qualification'))


def analyze(run=RUN):
    """Read only local source-bound receipts; absence never establishes live job state."""
    run = Path(run)
    deployment, preparation = read(run/'deployment.json'), read(run/'preparation.json')
    local, source = Path(deployment['local_root']), deployment['source']
    manifest = read(local/'manifest.json')
    if preparation['source'] != source or digest_manifest(manifest) != source:
        raise ValueError('Sunday deployment/preparation/frozen source differ')
    control_path = ROOT/'lab/fresh_panel_h/controls.json'
    if digest(control_path) != manifest['lab/fresh_panel_h/controls.json']:
        raise ValueError('control bank differs from frozen source')
    bank = read(control_path)
    controls = {}
    for case in range(4):
        item = bank['controls'][str(2*case)]
        result = ROOT/'run_data/fresh-panel/failed-raw-20260926/arms'/str(2*case)/'result.json'
        if digest(result) != item['result_sha256'] or read(result)['loss'] != item['loss']:
            raise ValueError('retained S endpoint differs')
        controls[case] = item['loss']
    metadata = dict(source=source, generated_at=datetime.now(timezone.utc).isoformat(),
        local_evidence_only=True, controls_sha256=digest(control_path),
        deployment_sha256=digest(run/'deployment.json'), run_directory=str(run.resolve()))
    if not (run/'decision.json').exists():
        if any(key.startswith('arm-') for key in deployment['jobs']):
            raise ValueError('registered full arm without decision')
        return dict(metadata, decision_status='missing; full design not yet frozen',
                    **summarize([], controls))
    decision = read(run/'decision.json')
    if (decision['source'] != source or decision != read(local/'decision.json')
            or decision['science_arms'] != 8 or decision['full_endpoints_observed'] != 0):
        raise ValueError('source-bound Sunday decision differs')
    groups, replacement = load_attempts(run, deployment, decision, preparation['archive_sha256'])
    attempts = [attempt for group in groups for attempt in group]
    requests = [dict(index=a['index'], key=a['validation_key'], directory=a['raw_directory'])
                for a in attempts if a['status'] in VALID]
    checked = frozen_python(local/'source.tar.gz', manifest, preparation['archive_sha256'], VALIDATE,
        (local, source, json.dumps(requests)), timeout=300)
    results = json.loads(checked.stdout)
    for arm in attempts:
        if arm['status'] not in VALID:
            continue
        result = results[arm['validation_key']]
        if 'error' in result:
            arm.update(status='failed', detail='scientific validation failed: '+result['error'])
        elif result['allocation']['job_id'] != arm['job_id']:
            raise ValueError('scientific allocation differs from retained receipt')
        else:
            arm['loss'] = result['loss']
    return dict(metadata, decision_status='frozen', decision_choice=decision['choice'],
        replacement=replacement, decision_sha256=digest(run/'decision.json'),
        **summarize(select_logical_attempts(groups), controls))


def markdown(report):
    def value(number): return '—' if number is None else f'{number:+.6f}'
    lines = ['# Sunday power comparison', '', f'Source: `{report["source"]}`.', '',
        'Local retained evidence only. Lower loss is better; deltas are challenger minus S.', '',
        '| Arm | Method | Case | Repeat | Evidence | Loss | Delta vs S |',
        '|---|---|---|---|---|---:|---:|']
    for arm in report['arms']:
        lines.append(f'| {arm["index"]} | {arm["method"]} | {arm["case_id"]} | {arm["repeat"]} | '
            f'{arm["status"]} | {value(arm["loss"])} | {value(arm["delta_vs_s"])} |')
    if report.get('decision_status'):
        lines += ['', 'Design decision: '+report['decision_status']+'.']
    for arm in report['arms']:
        if arm['status'] not in VALID and arm.get('detail'):
            lines += ['', f'Arm {arm["index"]}: {arm["detail"]}.']
        if len(arm.get('attempts', [])) > 1:
            history = '; '.join(f'{a["attempt"]} job {a["job_id"]}: {a["status"]}' for a in arm['attempts'])
            lines += ['', f'Arm {arm["index"]} attempts — {history}. '
                      'Only the explicitly registered replacement can supply this logical endpoint.']
    lines += ['', '| A case | Valid repeats | Mean loss | Delta vs S |', '|---|---|---:|---:|']
    for case in report['A_cases']:
        lines.append(f'| {case["case_id"]} | {case["valid_repeats"]} | {value(case["mean_loss"])} | {value(case["delta_vs_s"])} |')
    lines += ['', 'A equal-case delta: '+value(report['A_aggregate']['equal_case_mean_delta'])+'. '
              'Repeats are averaged within case before averaging the four cases.', '']
    for panel in report['A_panels']:
        lines.append(f'Replicate panel {panel["repeat"]+1}: '+
            (f'mean {value(panel["mean_loss"])}, delta {value(panel["mean_delta_vs_s"])}.' if panel['complete']
             else f'incomplete; missing valid cases {panel["missing_cases"]}.'))
    lines += ['', f'Advancement diagnostic: **{report["advancement_diagnostic"]["status"]}**. '
        'Requires both complete panels to improve and an aggregate delta ≤ −0.01. '
        'This does not authorize promotion or submission.', '',
        'B stress-pair delta: '+value(report['B_stress']['mean_delta_vs_s'])+'. '
        'Cases 2/3 were selected historical extremes; this pair cannot qualify a submission.', '',
        'The reused S bank contains one run per case. Challenger repeats do not estimate S variability. '
        'These inspected public cases and A100 runs do not establish hidden-case or H100 performance.', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Write derived/summary.json and summary.md')
    args = parser.parse_args()
    report = analyze()
    payload = json.dumps(report, indent=2, allow_nan=False)+'\n'
    if args.write:
        target = RUN/'derived'
        target.mkdir(exist_ok=True)
        (target/'summary.json').write_text(payload)
        (target/'summary.md').write_text(markdown(report))
    print(payload, end='')


if __name__ == '__main__':
    main()

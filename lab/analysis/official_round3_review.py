"""Reconstruct all official Round3 tables and produce a source-bound review.

Run: .venv/bin/python -m lab.analysis.official_round3_review --release PATH --output PATH
No Objective calls; all computations use released summary CSVs.
"""
import argparse
import csv
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean, median, stdev
from math import isclose, sqrt

from lab.analysis.official_round3_statistics import checkpoint_gain_bound, paired_summary

MINUTES = (15, 30, 60, 120, 180, 240)


def read_rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def close(actual, expected, label):
    if not isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12):
        raise ValueError(f'{label}: {actual} != {expected}')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def analyze(release, own='s_boehler'):
    manifest = json.loads((release / 'manifest.json').read_text())
    for entry in manifest['files']:
        path = release / entry['path']
        if path.stat().st_size != entry['bytes'] or sha(path) != entry['sha256']:
            raise ValueError(f'Manifest mismatch: {path}')
    leaderboard, runs, checkpoints, summaries, seeds = [read_rows(release / name)
        for name in ('leaderboard.csv', 'runs.csv', 'checkpoints.csv',
                     'checkpoint_summary.csv', 'seeds.csv')]
    if (len(leaderboard), len(runs)) != (manifest['participant_count'], manifest['run_count']):
        raise ValueError('Release counts differ from manifest')
    seedmap = {r['run_number']: r for r in seeds}
    runmap = {(r['participant_id'], r['run_number']): r for r in runs}
    cpmap = {(r['participant_id'], r['run_number'], int(r['elapsed_minutes'])): r
             for r in checkpoints}
    if len(runmap) != len(runs) or len(cpmap) != len(checkpoints):
        raise ValueError('Duplicate run or checkpoint identity')
    if len(checkpoints) != len(runs) * len(MINUTES):
        raise ValueError('Incomplete checkpoint grid')
    endpoints = {}
    participant_review = []
    maximum_mean_error = 0.0
    for participant in leaderboard:
        pid = participant['participant_id']
        selected = [r for r in runs if r['participant_id'] == pid]
        if {r['run_number'] for r in selected} != set(seedmap):
            raise ValueError(f'{pid}: incomplete shared seed set')
        scores = [float(r['score_loss']) for r in selected]
        endpoints[pid] = {r['run_number']: float(r['score_loss']) for r in selected}
        for field, value in [('mean_feasible_loss', mean(scores)), ('score_std', stdev(scores)),
                             ('score_sem', stdev(scores)/sqrt(len(scores))),
                             ('score_median', median(scores)), ('minimum_run_score', min(scores)),
                             ('maximum_run_score', max(scores))]:
            close(value, float(participant[field]), f'{pid}:{field}')
        maximum_mean_error = max(maximum_mean_error,
            abs(mean(scores) - float(participant['mean_feasible_loss'])))
        folder = release / 'participants' / pid
        summary = json.loads((folder / 'summary.json').read_text())
        if any(str(summary[k]) != v for k, v in participant.items()):
            raise ValueError(f'{pid}: participant summary differs from leaderboard')
        if read_rows(folder / 'runs.csv') != selected:
            raise ValueError(f'{pid}: participant runs differ')
        owncp = [r for r in checkpoints if r['participant_id'] == pid]
        if read_rows(folder / 'checkpoints.csv') != owncp:
            raise ValueError(f'{pid}: participant checkpoints differ')
        published = [r for r in summaries if r['participant_id'] == pid]
        if read_rows(folder / 'convergence.csv') != published:
            raise ValueError(f'{pid}: participant convergence differs')
        cpsummary = []
        for minute in MINUTES:
            rows = [cpmap[(pid, r['run_number'], minute)] for r in selected]
            values = [float(r['best_feasible_loss']) for r in rows if r['best_feasible_loss']]
            exact = sum(r['is_exact'] == 'True' for r in rows)
            released = next(r for r in published if int(r['elapsed_minutes']) == minute)
            if int(released['runs_with_value']) != len(values):
                raise ValueError('Checkpoint denominator mismatch')
            for field, actual in [('exact_run_count', exact),
                                  ('missing_run_count', len(selected)-len(values)),
                                  ('conservative_upper_bound_run_count',
                                   sum(r['status']=='conservative_upper_bound' for r in rows))]:
                if actual != int(released[field]):
                    raise ValueError(f'Checkpoint {field} mismatch')
            if values:
                close(mean(values), float(released['mean_best_feasible_loss']), 'checkpoint mean')
                for field, actual in [('median_best_feasible_loss', median(values)),
                                      ('minimum_best_feasible_loss', min(values)),
                                      ('maximum_best_feasible_loss', max(values))]:
                    close(actual, float(released[field]), field)
                if len(values) > 1:
                    close(stdev(values), float(released['std_best_feasible_loss']), 'checkpoint std')
                    close(stdev(values)/sqrt(len(values)),
                          float(released['sem_best_feasible_loss']), 'checkpoint SEM')
            cpsummary.append(dict(minutes=minute, mean=mean(values) if values else None,
                observed_cases=len(values), exact_cases=exact,
                interpretation='exact' if exact == len(selected) else 'sampled_upper_bound_or_missing'))
        for r in selected:
            final = cpmap[(pid, r['run_number'], 240)]
            if final['is_exact'] != 'True' or float(final['best_feasible_loss']) != float(r['score_loss']):
                raise ValueError('Final endpoint mismatch')
            for minute in MINUTES:
                cp = cpmap[(pid, r['run_number'], minute)]
                if cp['best_feasible_loss']:
                    checkpoint_gain_bound(float(cp['best_feasible_loss']), float(r['score_loss']),
                                          cp['is_exact'] == 'True')
        late = [r for r in selected if r['time_to_best_precision'] == 'exact'
                and float(r['time_to_best_minutes']) > 180]
        participant_review.append(dict(**participant, checkpoints=cpsummary,
            exact_best_after_180_minutes=len(late),
            exact_best_after_230_minutes=sum(r['time_to_best_precision'] == 'exact'
                and float(r['time_to_best_minutes']) > 230 for r in selected),
            fallback_runs_count=sum(r['used_random_search_fallback'] == 'True' for r in selected)))
    paired = [dict(participant_id=p['participant_id'], rank=int(p['rank']),
                   **paired_summary(endpoints[own], endpoints[p['participant_id']]))
              for p in leaderboard if p['participant_id'] != own]
    ownruns = [dict(**seedmap[r['run_number']], score=float(r['score_loss']),
                    time_to_best_minutes=float(r['time_to_best_minutes']),
                    evaluation_count=int(r['evaluation_count'])) for r in runs if r['participant_id'] == own]
    ownreview = next(p for p in participant_review if p['participant_id'] == own)
    before = next(c for c in ownreview['checkpoints'] if c['minutes'] == 180)
    return dict(source=str(release), manifest_sha256=sha(release/'manifest.json'),
        verified_manifest_files=len(manifest['files']), participants=len(leaderboard), runs=len(runs),
        checkpoints=len(checkpoints), maximum_mean_error=maximum_mean_error,
        checkpoint_status_counts=dict(Counter(r['status'] for r in checkpoints)),
        exact_checkpoint_counts={m:sum(r['is_exact']=='True' for r in checkpoints
            if int(r['elapsed_minutes'])==m) for m in MINUTES},
        participant_review=participant_review, own_runs=ownruns, own_vs_all_paired=paired,
        own_last_hour_gain=checkpoint_gain_bound(before['mean'], float(ownreview['mean_feasible_loss']),
                                               before['exact_cases']==len(seeds)),
        limitations=['Same seed pairs support descriptive paired endpoints, not hidden-rank forecasts.',
                     'One optimizer seed per topology; participants are not independent topology replicates.',
                     'Sampled checkpoints are upper bounds except marked exact.',
                     'Observation feasibility fractions do not measure all evaluated candidates.',
                     'Competitor algorithms and organizer-repaired own code bytes are unavailable.'])


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--release', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    result = analyze(args.release)
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / 'round3.json').write_text(json.dumps(result, indent=2, allow_nan=False)+'\n')
    print(json.dumps({k:result[k] for k in ('participants','runs','checkpoints',
                    'verified_manifest_files','exact_checkpoint_counts','own_last_hour_gain')}, indent=2))


if __name__ == '__main__':
    main()

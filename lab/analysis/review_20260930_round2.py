"""Validate the complete Round 2 public release and retain checkpoint uncertainty."""
import csv
from collections import Counter, defaultdict
from statistics import mean

from review_20260930_common import OUT, ROOT, read, relative, save, sha

RELEASE = ROOT / 'run_data/official_round2/53c672eca12d/competition_data/round2'


def rows(name):
    with (RELEASE / name).open() as stream:
        return list(csv.DictReader(stream))


def number(row, key):
    return float(row[key])


def main():
    manifest = read(RELEASE / 'manifest.json')
    for entry in manifest['files']:
        path = RELEASE / entry['path']
        assert path.stat().st_size == entry['bytes'], path
        assert sha(path) == entry['sha256'], path
    runs, checkpoints, leaderboard, seeds = map(rows, (
        'runs.csv', 'checkpoints.csv', 'leaderboard.csv', 'seeds.csv'))
    assert (len(runs), len(checkpoints), len(leaderboard), len(seeds)) == (600, 3600, 60, 10)
    runmap = {(r['participant_id'], r['run_number']): r for r in runs}
    assert len(runmap) == len(runs)
    cpmap = {(r['participant_id'], r['run_number'], r['elapsed_minutes']): r for r in checkpoints}
    assert len(cpmap) == len(checkpoints)
    for key, row in runmap.items():
        final = cpmap[(*key, '240')]
        assert final['is_exact'] == 'True'
        assert number(final, 'best_feasible_loss') == number(row, 'score_loss')
    errors = []
    for row in leaderboard:
        selected = [r for r in runs if r['participant_id'] == row['participant_id']]
        assert len(selected) == 10
        error = abs(mean(number(r, 'score_loss') for r in selected) - number(row, 'mean_feasible_loss'))
        errors.append(error)
        assert error < 1e-12
    our_id, fifth, winner = 's_boehler', leaderboard[4]['participant_id'], leaderboard[0]['participant_id']
    gaps = []
    for seed in seeds:
        key = seed['run_number']
        ours, f, w = [runmap[(participant, key)] for participant in (our_id, fifth, winner)]
        gaps.append(dict(**seed, ours=number(ours, 'score_loss'),
            fifth=number(f, 'score_loss'), winner=number(w, 'score_loss'),
            ours_minus_fifth=number(ours, 'score_loss')-number(f, 'score_loss'),
            ours_minus_winner=number(ours, 'score_loss')-number(w, 'score_loss'),
            time_to_best_minutes=number(ours, 'time_to_best_minutes')))
    sampled = []
    for minute in ('15', '30', '60', '120', '180', '240'):
        for participant in (our_id, fifth, winner):
            selected = [r for r in checkpoints if r['participant_id'] == participant
                        and r['elapsed_minutes'] == minute]
            sampled.append(dict(participant=participant, minutes=int(minute),
                published_mean=mean(number(r, 'best_feasible_loss') for r in selected),
                exact_cases=sum(r['is_exact'] == 'True' for r in selected),
                status='exact' if all(r['is_exact'] == 'True' for r in selected)
                       else 'upper_bound_on_true_mean'))
    our180 = next(r for r in sampled if r['participant'] == our_id and r['minutes'] == 180)
    our240 = next(r for r in sampled if r['participant'] == our_id and r['minutes'] == 240)
    sumgap = sum(r['ours_minus_fifth'] for r in gaps)
    concentration = sum(r['ours_minus_fifth'] for r in gaps if r['run_number'] in ('8', '10')) / sumgap
    ourruns = [r for r in runs if r['participant_id'] == our_id]
    result = dict(source=relative(RELEASE), manifest_sha256=sha(RELEASE / 'manifest.json'),
        manifest_members_verified=len(manifest['files']), runs=len(runs), checkpoints=len(checkpoints),
        participants=len(leaderboard), topology_seed_pairs=seeds,
        maximum_mean_reconstruction_error=max(errors),
        exact_checkpoint_counts={m: sum(r['is_exact'] == 'True' for r in checkpoints
                                    if r['elapsed_minutes'] == str(m))
                                 for m in (15, 30, 60, 120, 180, 240)},
        checkpoint_status_counts=dict(Counter(r['status'] for r in checkpoints)),
        all_run_fallback_count=sum(r['used_random_search_fallback'] == 'True' for r in runs),
        paired_gaps=gaps, selected_checkpoint_means=sampled,
        ours={**next(r for r in leaderboard if r['participant_id'] == our_id),
              'last_hour_gain_upper_bound': our180['published_mean']-our240['published_mean'],
              'last_hour_exact_magnitude_available': False,
              'exact_late_record_cases': sum(number(r, 'time_to_best_minutes') > 180 for r in ourruns),
              'run8_run10_share_of_net_fifth_place_gap': concentration},
        limitations=['published intermediate values are sampled upper bounds except marked exact',
                     'all600 final endpoints exact; no competitor source or full trajectory',
                     'one optimizer seed per topology; 60 methods are not600 independent tasks',
                     'ten common topologies allow paired comparison, not a new hidden-rank forecast'])
    save(OUT / 'round2.json', result)
    print('Manifest members verified:', len(manifest['files']))
    print('600 exact final correspondences;60 means; maximum error:', max(errors))
    print('Exact checkpoints:', result['exact_checkpoint_counts'])
    print('Our last-hour gain upper bound:', result['ours']['last_hour_gain_upper_bound'])
    print('Exact late record cases:', result['ours']['exact_late_record_cases'])
    print('Runs8/10 share of net fifth-place gap:', concentration)


if __name__ == '__main__':
    main()

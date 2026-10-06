"""Source-bound monthly context without treating different cases as paired."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from statistics import mean


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def monthly_context(releases, own='s_boehler'):
    records = []
    seedsets = []
    for release in releases:
        manifest = json.loads((release / 'manifest.json').read_text())
        for entry in manifest['files']:
            path = release / entry['path']
            if path.stat().st_size != entry['bytes'] or sha(path) != entry['sha256']:
                raise ValueError(f'Manifest mismatch: {path}')
        leaderboard = rows(release / 'leaderboard.csv')
        ownrow = next(r for r in leaderboard if r['participant_id'] == own)
        ownruns = [r for r in rows(release / 'runs.csv') if r['participant_id'] == own]
        if abs(mean(float(r['score_loss']) for r in ownruns)-float(ownrow['mean_feasible_loss'])) > 1e-12:
            raise ValueError('Own mean mismatch')
        seeds = rows(release / 'seeds.csv')
        seedsets.append({r['topology_seed'] for r in seeds})
        records.append(dict(source=str(release), manifest_sha256=sha(release / 'manifest.json'),
            verified_files=len(manifest['files']), own=ownrow, shared_seed_pairs=seeds,
            own_run_count=len(ownruns), participant_count=len(leaderboard)))
    overlap = [{ 'round_a': i+1, 'round_b': j+1,
                'shared_topology_count': len(seedsets[i] & seedsets[j])}
               for i in range(len(records)) for j in range(i+1, len(records))]
    return dict(rounds=records, topology_overlap=overlap,
                supports_paired_cross_round_method_effect=False,
                limitations=['Monthly topology distributions and submitted artifacts differ.',
                             'Organizer repair and runtime differences prevent an exact N transfer claim.',
                             'Monthly score/rank changes do not estimate regression or improvement.'])


def main():
    parser = argparse.ArgumentParser(__doc__)
    parser.add_argument('--release', type=Path, action='append', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    args.output.write_text(json.dumps(monthly_context(args.release), indent=2, allow_nan=False)+'\n')


if __name__ == '__main__':
    main()

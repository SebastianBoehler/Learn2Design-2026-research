"""Reconstruct late selected-panel endpoints from retained raw; never evaluate."""
from collections import defaultdict
from statistics import mean

from review_20260930_common import OUT, ROOT, at, read, reconstruct, relative, save, sha


def record(path, campaign, missing_result=False):
    directory = path.parent
    result_path = directory / 'result.json'
    metadata_path = directory / 'pre-evaluation.json' if missing_result else result_path
    metadata = read(metadata_path)
    generic = path.name == 'trace.json'
    assignment = read(directory.parent / 'assignment.json') if generic else metadata['assignment']
    horizon = assignment['scored_seconds'] if generic else assignment['scored_target']
    rebuilt = reconstruct(path, horizon)
    if not missing_result:
        expected = metadata['endpoint']['score'] if generic else metadata['loss']
        if rebuilt['endpoint'] != expected:
            raise ValueError('endpoint disagrees with raw: ' + str(path))
    files = metadata.get('files', {})
    checked = 0
    for name in [path.name, 'pre-evaluation.json', 'scored-start.json']:
        if name in files:
            if sha(directory / name) != files[name]:
                raise ValueError('frozen raw hash mismatch: ' + str(directory / name))
            checked += 1
    source = metadata['source']
    source_hash = source['sha256'] if generic else source
    if generic and sha(directory / source['archive']) != source_hash:
        raise ValueError('source archive mismatch')
    return dict(campaign=campaign, raw=relative(path), raw_sha256=sha(path),
                metadata=relative(metadata_path), metadata_sha256=sha(metadata_path),
                source_sha256=source_hash, assignment=assignment,
                base_hash=metadata['identity']['base_hash'],
                method=assignment['method'], horizon_seconds=horizon,
                finalized=not missing_result, frozen_raw_hashes_checked=checked,
                prefix={str(t): at(rebuilt['curve'], t) for t in [900, 3600, 7200, 10800, 14400]},
                **{k: v for k, v in rebuilt.items() if k != 'curve'})


def main():
    arms = []
    patterns = [
        ('S-fresh', 'run_data/fresh-panel/failed-raw-20260926/arms/*/curve.json'),
        ('H-fresh', 'run_data/fresh-panel-h/retained-20260926/arms/*/curve.json'),
        ('FU-fresh', 'run_data/fresh-panel-fu/retained-20260927/arms/*/curve.json'),
        ('Sunday', 'run_data/sunday-power/retained/raw/arm-*/curve.json'),
        ('Sunday-replacements', 'run_data/sunday-power/replacement-plan/retained/raw/arm-*/curve.json'),
        ('Deadline', 'run_data/deadline-panel/proposed-20260928-1000/retained/arm-*/run/trace.json'),
    ]
    for campaign, pattern in patterns:
        for path in sorted(ROOT.glob(pattern)):
            arms.append(record(path, campaign))
    missing = ROOT / 'run_data/fresh-panel-h/retained-20260927/arms/3/curve.json'
    arms.append(record(missing, 'H-fresh', missing_result=True))
    assert len(arms) == 36
    by_case = defaultdict(dict)
    for arm in arms:
        if arm['campaign'] in {'S-fresh', 'H-fresh', 'FU-fresh'}:
            by_case[arm['base_hash']][arm['method']] = arm['endpoint']
    assert len(by_case) == 4
    panel = {method: mean(case[method] for case in by_case.values())
             for method in ['S', 'H', 'FIXED_U', 'FAITHFUL_DONOR']}
    sunday = defaultdict(list)
    for arm in arms:
        if arm['campaign'].startswith('Sunday'):
            sunday[arm['base_hash']].append(arm['endpoint'])
    assert len(sunday) == 4 and all(len(v) == 2 for v in sunday.values())
    sunday_mean = mean(mean(v) for v in sunday.values())
    deadline = defaultdict(dict)
    for arm in arms:
        if arm['campaign'] == 'Deadline':
            deadline[arm['assignment']['case']][arm['method']] = arm['endpoint']
    assert len(deadline) == 3
    summaries = dict(fresh_panel=panel, sunday_equal_case_mean=sunday_mean,
                     sunday_delta_vs_S=sunday_mean - panel['S'],
                     deadline=deadline,
                     deadline_N_minus_S=mean(x['N'] - x['S'] for x in deadline.values()),
                     deadline_R_minus_S_selected_two=mean(x['R'] - x['S'] for x in deadline.values() if 'R' in x))
    save(OUT / 'late-campaigns.json', dict(arms=arms, summaries=summaries,
         scope='Raw endpoint reconstruction, selected panels; historical validation verdicts remain separate.',
         exclusions=['mechanics', 'failed original allocations without complete terminal traces',
                     'pilots', 'repeat retention snapshots'],
         caveats=['H arm 3 lacks finalized result; four-case H mean is provisional.',
                  'S-fresh frozen validator failed; raw endpoints remain independently reconstructable.',
                  'Sunday two ULP-sensitive arms remain provisionally validated.',
                  'Different proposal seeds and observation schedules limit mechanism attribution.',
                  'Reused panels are development evidence, not independent hidden-topology confirmation.']))
    print(summaries)


if __name__ == '__main__':
    main()

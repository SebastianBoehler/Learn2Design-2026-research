"""Inventory and reconstruct retained September 23–26 campaigns, without replay."""
from collections import Counter, defaultdict
from statistics import mean

from review_20260930_common import OUT, ROOT, at, read, reconstruct, relative, save, sha

ROOTS = ['full-retention-20260924', 'overnight-wave', 'quota-dev',
         'second-wave', 'next-wave', 'followup-wave', 'fresh-pair']


def main():
    arms, excluded = [], []
    for root in ROOTS:
        for path in sorted((ROOT / 'run_data' / root).rglob('curve.json')):
            result_path = path.with_name('result.json')
            if not result_path.exists():
                excluded.append(dict(raw=relative(path), reason='missing result'))
                continue
            result = read(result_path)
            assignment = result['assignment']
            horizon = result.get('horizon')
            if horizon is not None and horizon != 'full14400':
                excluded.append(dict(raw=relative(path), reason=horizon))
                continue
            if assignment.get('pilot') or result['scored_seconds'] < 14399:
                excluded.append(dict(raw=relative(path), reason='pilot or incomplete scored horizon'))
                continue
            assert assignment['seconds'] == 14400
            rebuilt = reconstruct(path)
            assert rebuilt['endpoint'] == result['loss'], relative(path)
            expected = result.get('files', {}).get('curve.json')
            if expected is not None:
                assert sha(path) == expected, relative(path)
            campaign = path.relative_to(ROOT / 'run_data').parts[0]
            if root == 'full-retention-20260924':
                campaign = path.relative_to(ROOT / 'run_data' / root).parts[0]
            arms.append(dict(campaign=campaign, raw=relative(path), raw_sha256=sha(path),
                        result=relative(result_path), result_sha256=sha(result_path),
                        frozen_curve_hash_checked=expected is not None,
                        source_sha256=result['source'], assignment=assignment,
                        base_hash=result['identity']['base_hash'], method=assignment['method'],
                        phase_log=result.get('phase_log'), main_started_seconds=result.get('main_started_seconds'),
                        prefix={str(t): at(rebuilt['curve'], t) for t in [900, 3600, 7200, 10800, 14400]},
                        **{k: v for k, v in rebuilt.items() if k != 'curve'}))
    assert len(arms) == 58
    assert len({a['raw_sha256'] for a in arms}) == 58
    groups = defaultdict(list)
    for arm in arms:
        groups[(arm['campaign'], arm['method'])].append(arm)
    summaries = []
    for (campaign, method), rows in sorted(groups.items()):
        summaries.append(dict(campaign=campaign, method=method, n=len(rows),
                         bases=len({r['base_hash'] for r in rows}),
                         mean_endpoint=mean(r['endpoint'] for r in rows),
                         optimizer_seeds=[r['assignment']['optimizer_seed'] for r in rows],
                         mean_value_samples=mean(r['value_samples'] for r in rows)))
    save(OUT / 'september-campaigns.json', dict(arms=arms, excluded=excluded,
         counts=dict(Counter(a['campaign'] for a in arms)), descriptive_groups=summaries,
         scope='Independent complete endpoint and curve-hash checks; not mechanism replay or new frozen qualification.',
         limitations=['Group means only describe their recorded panel; methods with different case sets are incomparable.',
                     'Reused controls, source changes and outcome-selected followups require report-level comparability.',
                     'Full-retention hashes here cover curve/result bytes, not all multi-gigabyte array inventories.',
                     'Short mechanics/pilot runs are recorded as exclusions, not interpreted as family rejection.']))
    print('Reconstructed', len(arms), 'full endpoints; excluded', len(excluded), 'short/missing records')
    print(dict(Counter(a['campaign'] for a in arms)))


if __name__ == '__main__':
    main()

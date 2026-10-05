"""Join already reconstructed raw evidence without counting aliases as runs."""
from collections import Counter

from review_20260930_common import OUT, ROOT, read, reconstruct, relative, save, sha


def main():
    records = []
    for filename in ['round3.json', 'late-campaigns.json', 'september-campaigns.json']:
        ledger = read(OUT / filename)
        for arm in ledger['arms']:
            assignment = arm.get('assignment', arm)
            records.append(dict(raw=arm['raw'], raw_sha256=arm['raw_sha256'],
                endpoint=arm['endpoint'], base_hash=arm['base_hash'],
                topology_seed=assignment['topology_seed'], optimizer_seed=assignment['optimizer_seed'],
                source_sha256=arm['source_sha256'], method=arm['method'],
                horizon_seconds=14400, ledger=relative(OUT / filename),
                finalized=arm.get('finalized', True)))
    evolution = read(OUT / 'evolution/evidence.json')
    for key in ['public_reference', 'mixed_age', 'old_submission', 'prefix_reversals']:
        for pair in evolution[key]:
            for method, arm in pair['arms'].items():
                identity = arm['identity']
                source = arm['source']
                records.append(dict(raw=arm['raw'], raw_sha256=arm['raw_sha256'],
                    endpoint=arm['endpoint'], base_hash=identity['base_hash'],
                    topology_seed=identity['topology_seed'], optimizer_seed=identity['optimizer_seed'],
                    source_sha256=source, method=method, horizon_seconds=14400,
                    ledger=relative(OUT / 'evolution/evidence.json'), finalized=True))
    night = read(OUT / 'physics/night-physical-profile.json')
    for arm in night['arms']:
        directory = ROOT / f"run_data/night-refine/retained/raw/arm-{arm['arm']}"
        raw = directory / 'curve.json'
        result = read(directory / 'result.json')
        digest = sha(raw)
        assert digest == result['files']['curve.json']
        assert reconstruct(raw)['endpoint'] == arm['endpoint']['loss']
        records.append(dict(raw=relative(raw), raw_sha256=digest,
            endpoint=arm['endpoint']['loss'], base_hash=arm['assignment']['base_hash'],
            topology_seed=arm['assignment']['topology_seed'], optimizer_seed=arm['assignment']['optimizer_seed'],
            source_sha256=arm['source'], method=arm['method'], horizon_seconds=14400,
            ledger=relative(OUT / 'physics/night-physical-profile.json'), finalized=True))
    assert len(records) == 150
    assert len({r['raw'] for r in records}) == 150
    assert len({r['raw_sha256'] for r in records}) == 150
    campaigns = read(ROOT / 'research_artifact/catalog/current_campaigns.json')['campaigns']
    save(OUT / 'coverage.json', dict(full_local_runs=records,
        counts=dict(full_local_endpoints=150, unique_local_bases=len({r['base_hash'] for r in records}),
                    finalized_local_records=sum(r['finalized'] for r in records),
                    official_round2_endpoints=600, official_round2_shared_topologies=10,
                    official_round2_checkpoints=3600, early_archived_summary_rows=20,
                    historical_short_action_rows=33),
        full_runs_by_ledger=dict(Counter(r['ledger'] for r in records)),
        catalog=[{k: row[k] for k in ['id', 'state', 'source_sha256', 'report', 'reproduction']}
                 for row in campaigns],
        gaps=['Selective earlier EXP coverage; not a census of .weco or every historical experiment.',
              'Short action rows include failed/no-feasible records; they are not full-budget endpoints.',
              'One H endpoint has no finalized result; two Sunday endpoints retain provisional frozen validation.',
              'Repeated optimizer seeds, reused topology cases and different sources are not independent hidden cases.',
              'Recorded full trace reconstruction is distinct from replaying all parameter transitions or simulator calls.',
              'Official competitor trajectories/source and hidden topology law are unavailable.',
              'Current catalog flight retention label predates complete local retention receipt.',
              'Some historical gate graph states and current generated page are stale dated overlays.']))
    print('150 unique full raw runs;', len({r['base_hash'] for r in records}), 'unique recorded topology bases')


if __name__ == '__main__':
    main()

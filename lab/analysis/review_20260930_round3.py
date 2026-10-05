"""Reconstruct every initial/repeat Round 3 science arm from retained raw."""
from statistics import mean

from review_20260930_common import OUT, ROOT, at, read, reconstruct, relative, save, sha
from review_20260930_common import verify_evidence


def inputs():
    root = ROOT / 'run_data/round3-preparation-20260929'
    for campaign, label, cases, methods in (
            ('campaign-galvani-independent', 'initial', ('F1', 'F2'), ('S', 'N', 'R')),
            ('campaign-galvani-fourth-device-fix', 'supplement', ('F3',), ('N', 'R'))):
        for case in cases:
            for method in methods:
                yield label, root / campaign / 'results' / f'{case}-{method}'
    terminal = ROOT / 'run_data/round3-repeat-20260930/retained/terminal'
    for case in ('F1', 'F3'):
        for method in ('N', 'R'):
            candidates = list((terminal / f'{case}repeat-{method}').glob(
                f'*/results/{case}repeat-{method}'))
            if len(candidates) != 1:
                raise ValueError('ambiguous terminal retention')
            yield 'repeat', candidates[0]


def main():
    arms = []
    for cohort, directory in inputs():
        verified = verify_evidence(directory)
        result, runtime = read(directory / 'result.json'), read(directory / 'runtime.json')
        assignment = result['assignment']
        raw = reconstruct(directory / 'trace.json')
        assert raw['endpoint'] == result['endpoint']['score'], directory
        assert raw['best_seconds'] == result['endpoint']['best_seconds'], directory
        assert result['execution']['status'] == 'returned', directory
        assert result['returned_at_scored_seconds'] >= 14400, directory
        assert raw['value_samples'] == result['endpoint']['value_samples'], directory
        assert raw['feasible_samples'] == result['endpoint']['feasible_samples'], directory
        assert assignment['base_hash'] == result['identity']['base_hash'], directory
        arm = dict(cohort=cohort, **assignment, **raw,
            source_sha256=result['source_sha256'], raw=relative(directory / 'trace.json'),
            raw_sha256=sha(directory / 'trace.json'), evidence_files_verified=verified,
            runtime_sha256=sha(directory / 'runtime.json'),
            runtime={key: runtime[key] for key in (
                'job_id', 'hostname', 'gpu_uuid', 'gpu_name', 'cpu_count',
                'memory_limit_bytes', 'packages', 'runtime_compatibility_sha256')},
            wall_seconds=result['wall_seconds'], checkpoint_seconds=result['checkpoint_seconds'],
            main_steps=result['policy']['main_steps'],
            refinement=result['policy']['refinement'],
            warmup_recovery=[x for x in result['policy']['phase_log']
                             if 'screen warm failed' in x],
            prefixes={str(t): at(raw['curve'], t) for t in
                      (60, 300, 900, 1800, 3600, 7200, 10800, 13800, 14300, 14400)})
        arm['assignment_case'] = arm['case']
        arm['case'] = {'F1repeat': 'F1', 'F3repeat': 'F3'}.get(arm['case'], arm['case'])
        arms.append(arm)
    pairs = []
    for case, seed in sorted({(r['case'], r['optimizer_seed']) for r in arms}):
        selected = {r['method']: r for r in arms if r['case'] == case and r['optimizer_seed'] == seed}
        n, r = selected['N'], selected['R']
        assert n['base_hash'] == r['base_hash']
        pairs.append(dict(case=case, optimizer_seed=seed, cohort=n['cohort'],
            base_hash=n['base_hash'], N=n['endpoint'], R=r['endpoint'],
            N_minus_R=n['endpoint']-r['endpoint'],
            prefix_deltas={t: n['prefixes'][t]-r['prefixes'][t]
                           for t in n['prefixes'] if n['prefixes'][t] is not None
                           and r['prefixes'][t] is not None}))
    assert len({r['base_hash'] for r in arms}) == 3
    for case in ('F1', 'F2', 'F3'):
        assert len({r['base_hash'] for r in arms if r['case'] == case}) == 1
    topology = {case: mean(p['N_minus_R'] for p in pairs if p['case'] == case)
                for case in ('F1', 'F2', 'F3')}
    summary = dict(arms=arms, paired=pairs, all_endpoints_exactly_reconstructed=True,
        initial_mean_delta=mean(p['N_minus_R'] for p in pairs if p['cohort'] != 'repeat'),
        repeat_mean_delta=mean(p['N_minus_R'] for p in pairs if p['cohort'] == 'repeat'),
        topology_averaged_deltas=topology, topology_averaged_mean_delta=mean(topology.values()),
        leave_one_topology_out={case: mean(d for c, d in topology.items() if c != case)
                                for case in topology},
        limitations=['three unique topologies; five N/R pairs, not five independent cases',
                     'S has two initial arms only; adapted S differs from exact213',
                     'F3 extension and repeats selected after initial outcomes',
                     'A100 runtime; no H100 qualification; same seed is not same numerical path',
                     'independent minimum reconstruction is not a new full frozen-validator replay'])
    save(OUT / 'round3.json', summary)
    print('Reconstructed', len(arms), 'science arms and', len(pairs), 'N/R pairs')
    for p in pairs:
        print(p['case'], p['optimizer_seed'], f"N-R={p['N_minus_R']:.10f}")
    print('Topology mean:', summary['topology_averaged_mean_delta'])


if __name__ == '__main__':
    main()

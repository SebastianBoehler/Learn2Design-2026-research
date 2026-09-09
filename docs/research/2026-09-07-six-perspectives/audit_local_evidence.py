"""Read retained local evidence only; never import an evaluator or connect remotely.

Usage: python3 audit_local_evidence.py CANONICAL_CHECKOUT OUTPUT_DIRECTORY
The JSONL is a derived snapshot, not a replacement for frozen raw evidence.
"""
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys
import tarfile
import types


SPECS = (
    ('exp092', 'latest-377r.json', '20260907-0702', ('control', 'rank4', 'rank14')),
    ('exp092', 'latest-378.json', '2218', ('control', 'rank14')),
    ('exp094', 'latest-378.json', '20260907-1640', ('rank4',)),
    ('exp093', 'latest-379.json', '20260907-1022', ('control', 'rank4', 'rank14')),
    ('exp093', 'latest-380.json', '20260907-1918', ('control', 'rank4', 'rank14')),
    ('exp095', 'latest-381.json', '20260907-1918', ('rank4',)),
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    return json.loads(path.read_text())


def frozen_validator(root, deployment):
    archive = (root / 'source.tar.gz').read_bytes()
    assert sha(archive) == deployment['archive_sha256'], 'source archive hash'
    manifest = read(root / 'source-manifest.json')
    package = '_retained_' + deployment['source'][:12]
    sys.modules[package] = types.ModuleType(package)
    sys.modules[package].__path__ = []
    contents = {}
    with tarfile.open(root / 'source.tar.gz') as source:
        for member in source.getmembers():
            if member.isfile():
                data = source.extractfile(member).read()
                assert sha(data) == manifest[member.name], member.name
                if member.name.startswith('lab/public_reference/'):
                    contents[Path(member.name).stem] = data
    # These three inspected modules contain only local protocol/trace validation.
    for name in ('protocol', 'phases', 'analysis'):
        if name not in contents:
            continue
        module = types.ModuleType(package + '.' + name)
        module.__package__ = package
        sys.modules[module.__name__] = module
        exec(compile(contents[name], str(root / name), 'exec'), module.__dict__)
    return sys.modules[package + '.analysis'].validate


def audit_row(canonical, root, method, hashes, validator, deployment):
    relative = f'science/raw/{method}-result.json'
    raw = (root / relative).read_bytes()
    assert sha(raw) == hashes[relative], relative
    row = json.loads(raw)
    probe_path = root / f'science/raw/{method}-result.probe.json'
    validation_path = root / f'science/raw/{method}-validation.json'
    for path in (probe_path, validation_path):
        key = str(path.relative_to(root))
        assert sha(path.read_bytes()) == hashes[key], key
    validated = validator(row, read(probe_path), deployment['source'])
    assert validated == read(validation_path), 'own-source validation mismatch'
    accepted = []
    checkpoints = {}
    feasible_count = 0
    for event in row['trace']:
        if event['seconds'] > 14400:
            continue
        for loss, feasible in zip(event['losses'], event['feasible']):
            if feasible and loss is not None and math.isfinite(loss):
                accepted.append((event['seconds'], loss))
                feasible_count += 1
    for cutoff in (3600, 7200, 10800, 14400):
        eligible = [loss for seconds, loss in accepted if seconds <= cutoff]
        checkpoints[str(cutoff)] = min(eligible) if eligible else None
    best = min(loss for _, loss in accepted)
    assert best == validated['loss']
    best_time = next(seconds for seconds, loss in accepted if loss == best)
    return dict(topology=row['topology'], method=method, loss=best,
                checkpoints=checkpoints, first_final_best_seconds=best_time,
                eval_count=row['eval_count'], accepted_finite_feasible_count=feasible_count,
                scored_seconds=row['scored_seconds'], wall_seconds=row['wall_seconds'],
                raw=str((root / relative).relative_to(canonical)), raw_sha256=sha(raw),
                source=row['source'], source_archive_sha256=deployment['archive_sha256'],
                source_manifest_sha256=sha((root / 'source-manifest.json').read_bytes()),
                runtime_fingerprint=row['runtime']['runtime_fingerprint'],
                evaluator_fingerprint=row['runtime']['evaluator_fingerprint'],
                first_evaluation_sha256=row['first_evaluation_sha256'],
                identity=row['identity'], phase_log=row.get('phase_log', []),
                own_archive_validation=True, promotion_authorized=False)


def main(canonical, output):
    rows = []
    for experiment, deployment_file, stamp, methods in SPECS:
        deployment = read(canonical / 'run_data' / experiment / deployment_file)
        root = canonical / 'run_data' / experiment / deployment['name']
        hashes_path = root / f'heartbeat-{stamp}-hashes.json'
        hashes = read(hashes_path)
        validator = frozen_validator(root, deployment)
        for method in methods:
            row = audit_row(canonical, root, method, hashes, validator, deployment)
            row['hash_manifest'] = str(hashes_path.relative_to(canonical))
            row['hash_manifest_sha256'] = sha(hashes_path.read_bytes())
            rows.append(row)
    rows.sort(key=lambda row: (row['topology'], row['method']))
    paired = []
    for topology in (377, 378, 379, 380):
        arms = {row['method']: row for row in rows if row['topology'] == topology}
        assert len({arm['identity']['base_hash'] for arm in arms.values()}) == 1
        delta = arms['rank4']['loss'] - arms['control']['loss']
        paired.append(dict(topology=topology, delta=delta,
                           relative_reduction=-delta / arms['control']['loss']))
    references_checked = []
    for experiment in ('exp096', 'exp097'):
        path = canonical / 'run_data' / experiment / 'reference-comparators.json'
        for reference in read(path):
            raw = (canonical / reference['reference_file']).read_bytes()
            assert sha(raw) == reference['reference_sha256']
            row = json.loads(raw)
            for key in ('identity', 'source', 'first_evaluation_sha256'):
                assert row[key] == reference[key], (experiment, key)
            audited = next(r for r in rows if r['raw'] == reference['reference_file'])
            assert audited['loss'] == reference['reference_loss']
        references_checked.append(dict(path=str(path.relative_to(canonical)),
                                       sha256=sha(path.read_bytes())))
    snapshot_files = ['STATUS.md', 'lab/round2.json', 'lab/round2_usage.json',
                      'submissions/current/manifest.json', 'research_artifact/PAPER.md',
                      'research_artifact/catalog/experiments.json']
    summary = dict(canonical_checkout=str(canonical),
                   scope='Read-only local recomputation; no new Objective calls or remote checks.',
                   rows=len(rows), completed_paired_topologies=4,
                   paired=paired, mean_delta=statistics.mean(p['delta'] for p in paired),
                   median_delta=statistics.median(p['delta'] for p in paired),
                   leave_one_topology_out_means=[statistics.mean(
                       p['delta'] for p in paired if p['topology'] != held)
                       for held in (377, 378, 379, 380)],
                   references_checked=references_checked,
                   snapshot_hashes={p: sha((canonical / p).read_bytes()) for p in snapshot_files},
                   caveat='Topology378 rank4 uses a recovery allocation with NumPy RECORD drift. '
                          'Development selection and historical-reference reuse limit inference.')
    output.mkdir(parents=True, exist_ok=True)
    (output / 'evidence-rows.jsonl').write_text(''.join(
        json.dumps(row, separators=(',', ':')) + '\n' for row in rows))
    (output / 'evidence-summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps({k: v for k, v in summary.items() if k != 'snapshot_hashes'}, indent=2))


if __name__ == '__main__':
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())

"""Build a reproducible R draft using only the verified completed source archive."""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[2]
FROZEN = ROOT / 'run_data/deadline-panel/proposed-20260928-1000/source.zip'
SOURCE_SHA = 'ecf18801de6fdf56fea2e3689d7174c083f0851d97c0948b961ac81146b5688c'
ARCHIVE_SHA = '15d5f664efba74cca85240cc6ae15dcf6f65d9fc2df5da6df4435dd9681a7e34'
R_FORK_SHA = '7d2c450b896f9b0f20ae2bc4861d0dfaab1f339081e0aa4e9775fa19b7c6f13a'
FORKS = {'R': R_FORK_SHA,
         'S': 'aa26cd2561287bffca3846822af56312620cdf7553486047d667777796405c71',
         'N': 'b142e6dfd1e38d777ea13b9f679d520613f0c7b55b3428ca671b3e76096008b6'}
S_ZIP_SHA = 'b2b3baf3e7acf3d6f87e3bcfd4138cd0b0526bfdfb47dc63d581039f202ff35c'
MODULES = (
    'lab/__init__.py', 'lab/probe_allocation/__init__.py',
    'lab/probe_allocation/variants.py', 'lab/reset_age/algorithm.py',
    'lab/reset_age/patch.py', 'lab/reset_age/mixed.py', 'lab/reset_age/state.py',
    'lab/public_reference/screen_audit.py', 'lab/public_reference/phases.py',
)
ASSETS = ('assets/rank4_compatible.py', 'assets/dataset.h5',
          'assets/canonical_index.npz', 'requirements.txt',
          'REFERENCE_LICENSE.txt', 'REFERENCE_PROVENANCE.json')
ATTRIBUTION = '''# Method and source attribution

The inherited donor transplantation, screening, parallel Adam search, demes,
selection and kick architecture are from Imbernoulli/Learn2Design-2026:
https://github.com/Imbernoulli/Learn2Design-2026/blob/main/submission/parallel_adam_submission.py
The public reference source, license and donor assets retain their exact identities
from submission 213. REFERENCE_PROVENANCE.json records the upstream provenance.
Data is the public Differometor-30k corpus.

The fixed choices are S (submission 213 mixed clocks), N (native clocks), and
R (mixed clocks with uniform initial refinement). R gives the best 64 of 1024
screened starts 24 gradient evaluations each, then continues the 16-chain policy.
The selected method is recorded in SCIENTIFIC_IDENTITY.json. This package is an
entry-adapted comparator or candidate, not the original submission 213 ZIP.
The frozen implementation and support modules are copied without modification
from the completed DEADLINE-PANEL-20260928 source archive. The generated entry
delegates to that method, enables its measured x64 setting and raises on recorded
phase failures. All underlying inherited recovery paths remain source-identical.

The campaign's file observers and RecordedObjective are absent from this package.
This retains the optimizer source, not historical wall-clock trajectory equality.
SCIENTIFIC_IDENTITY.json records the complete dependency closure and this boundary.
This is an unqualified local draft. Static validation and import checks do not
establish H100 performance, official-container compatibility or upload approval.
'''


def digest(data):
    return hashlib.sha256(data).hexdigest()


def frozen_members(source):
    """Verify the entire original bundle before selecting portable dependencies."""
    source = Path(source)
    with source.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != ARCHIVE_SHA:
            raise ValueError('completed deadline source archive differs')
    with zipfile.ZipFile(source) as archive:
        manifest = json.loads(archive.read('source-manifest.json'))
        if (manifest['source_sha256'] != SOURCE_SHA
                or digest(json.dumps(manifest['files'], sort_keys=True).encode()) != SOURCE_SHA):
            raise ValueError('completed source manifest differs')
        if set(archive.namelist()) != set(manifest['files']) | {'source-manifest.json'}:
            raise ValueError('completed source archive inventory differs')
        for name, expected in manifest['files'].items():
            if digest(archive.read(name)) != expected:
                raise ValueError('completed source member differs: ' + name)
        selected = {name: archive.read('repo/' + name) for name in MODULES}
        selected.update({name: archive.read('package/' + name) for name in ASSETS})
    return selected


def package_contents(source=FROZEN, method='R'):
    if method not in FORKS:
        raise ValueError('Round 3 packages are limited to S, N and R')
    members = frozen_members(source)
    members['lab/reset_age/__init__.py'] = b''
    members['lab/public_reference/__init__.py'] = b''
    entry = Path(__file__).with_name('entry.py').read_text()
    if entry.count("METHOD = 'R'") != 1:
        raise ValueError('portable method entry anchor differs')
    members['submission.py'] = entry.replace("METHOD = 'R'", f'METHOD = {method!r}', 1).encode()
    members['ATTRIBUTION.md'] = ATTRIBUTION.encode()
    for name, content in members.items():
        if name.endswith('.py'):
            ast.parse(content, filename=name)
    identity = dict(schema='learn2design.round3-package.v1', method=method, qualified=False,
        uploaded=False, source_sha256=SOURCE_SHA, source_archive_sha256=ARCHIVE_SHA,
        submitted_reference=dict(id=213, zip_sha256=S_ZIP_SHA),
        algorithm_fork_sha256=FORKS[method],
        wrapper_changes=['direct Objective algorithm entry', 'enable measured x64',
                         'surface recorded phase failures'],
        excluded_observers=['RecordedObjective', 'screen_audit.install', 'campaign file telemetry'],
        historical_wallclock_equivalence=False,
        members={name: digest(data) for name, data in sorted(members.items())})
    members['SCIENTIFIC_IDENTITY.json'] = (json.dumps(identity, indent=2) + '\n').encode()
    return members, identity


def build(output, source=FROZEN, method='R'):
    output = Path(output)
    if output.exists():
        raise FileExistsError('draft archive already exists')
    members, identity = package_contents(source, method)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(members.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 9, 29, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    with output.open('rb') as stream:
        sha = hashlib.file_digest(stream, 'sha256').hexdigest()
    return dict(path=str(output.resolve()), sha256=sha, bytes=output.stat().st_size,
                archive_members=sorted(members), identity=identity)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--source', type=Path, default=FROZEN)
    parser.add_argument('--method', choices=tuple(FORKS), default='R')
    args = parser.parse_args()
    print(json.dumps(build(args.output, args.source, args.method), indent=2))

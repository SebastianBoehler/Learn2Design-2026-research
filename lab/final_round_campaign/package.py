"""Preserve submitted N bytes and freeze the two declared method forks."""
import hashlib
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[2]
FROZEN_N = ROOT / 'run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip'
N_SHA256 = '3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + '\n').encode()


def frozen_members():
    data = FROZEN_N.read_bytes()
    if digest(data) != N_SHA256:
        raise ValueError('submitted N archive differs')
    with zipfile.ZipFile(FROZEN_N) as archive:
        if len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('duplicate N archive members')
        members = {name: archive.read(name) for name in archive.namelist()}
    identity = json.loads(members['SCIENTIFIC_IDENTITY.json'])
    hashes = {name: digest(value) for name, value in members.items()
              if name != 'SCIENTIFIC_IDENTITY.json'}
    if identity['method'] != 'N' or hashes != identity['members']:
        raise ValueError('submitted N member identity differs')
    return data, members, identity


def entry_text(method, original):
    module = {'SG': 'final_round_sg', 'B': 'final_round_b'}[method]
    replacements = [
        ('from lab.probe_allocation.variants import load as _load',
         f'from lab.{module}.algorithm import load as _load'),
        ("METHOD = 'N'", f"METHOD = '{method}'"),
        ("    algorithm_str = {'S': 'mixed_clock_adam', 'N': 'native_clock_adam',\n"
         "                     'R': 'uniform_initial_refinement_mixed_clock_adam'}[METHOD]",
         f"    algorithm_str = '{module}'"),
        (" / 'assets/rank4_compatible.py', METHOD)", " / 'assets/rank4_compatible.py')"),
    ]
    text = original.decode()
    for before, after in replacements:
        if text.count(before) != 1:
            raise ValueError('N entry anchor is not unique: ' + before[:60])
        text = text.replace(before, after, 1)
    return text.encode()


def fork_members(method, original, parent):
    from importlib import import_module
    if (ROOT/'lab/reset_age/patch.py').read_bytes() != original['lab/reset_age/patch.py']:
        raise ValueError('local parent patch differs from packaged N; freeze must use its exact source')
    module_name = {'SG': 'final_round_sg', 'B': 'final_round_b'}[method]
    method_module = import_module('lab.' + module_name + '.algorithm')
    members = dict(original)
    members.pop('SCIENTIFIC_IDENTITY.json')
    members['submission.py'] = entry_text(method, original['submission.py'])
    files = sorted((ROOT / 'lab' / module_name).glob('*.py'))
    if not {'__init__.py', 'algorithm.py'} <= {p.name for p in files}:
        raise ValueError('method implementation is incomplete: ' + method)
    for path in files:
        members[path.relative_to(ROOT).as_posix()] = path.read_bytes()
    if method == 'B':
        members['lab/experiment_context.py'] = (ROOT/'lab/experiment_context.py').read_bytes()
    # Forks explicitly identify the text that is executed, including N's patches.
    native = method_module.fork_text(original['assets/rank4_compatible.py'].decode())
    hashes = {name: digest(value) for name, value in sorted(members.items())}
    identity = dict(schema='learn2design.final-round-package.v1', method=method,
        qualified=False, uploaded=False, parent_zip_sha256=N_SHA256,
        parent_scientific_identity=parent,
        source_sha256=digest(encoded(hashes)), algorithm_fork_sha256=digest(native.encode()),
        members=hashes)
    members['SCIENTIFIC_IDENTITY.json'] = encoded(identity)
    return members, identity


def prepare_packages(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('package output exists')
    n_data, original, parent = frozen_members()
    output.mkdir(parents=True, mode=0o700)
    (output / 'N.zip').write_bytes(n_data)
    identities = {'N': parent}
    for method in ('SG', 'B'):
        members, identities[method] = fork_members(method, original, parent)
        with zipfile.ZipFile(output / (method + '.zip'), 'x', compression=zipfile.ZIP_DEFLATED) as archive:
            for name, value in sorted(members.items()):
                info = zipfile.ZipInfo(name, date_time=(2026, 10, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = 0o644 << 16
                archive.writestr(info, value)
    return {method: dict(zip_sha256=digest((output / (method + '.zip')).read_bytes()),
                        scientific_identity=identity)
            for method, identity in identities.items()}

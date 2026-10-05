"""Copy exact N and build only the missing native-clock refinement cell."""
import hashlib
import json
from pathlib import Path
import zipfile

from .algorithm import with_refinement

ROOT = Path(__file__).resolve().parents[2]
FROZEN_N = ROOT / 'run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip'
N_SHA256 = '3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96'
NEW_MODULE = 'lab/native_refine_overnight/algorithm.py'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + '\n').encode()


def frozen_members():
    data = FROZEN_N.read_bytes()
    if digest(data) != N_SHA256:
        raise ValueError('frozen N archive SHA256 differs')
    with zipfile.ZipFile(FROZEN_N) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise ValueError('frozen N contains duplicate members')
        members = {name: archive.read(name) for name in names}
    identity = json.loads(members['SCIENTIFIC_IDENTITY.json'])
    hashes = {name: digest(value) for name, value in members.items()
              if name != 'SCIENTIFIC_IDENTITY.json'}
    if identity['method'] != 'N' or hashes != identity['members']:
        raise ValueError('frozen N member identity differs')
    return data, members, identity


def fork_text(members):
    namespace = {'__name__': 'frozen_N_reset_age_patch'}
    exec(compile(members['lab/reset_age/patch.py'],
                 'N.zip:lab/reset_age/patch.py', 'exec'), namespace)
    original = members['assets/rank4_compatible.py'].decode()
    native = namespace['source_text'](original, corrected=False)
    return with_refinement(native)


def entry_text(original):
    replacements = [
        ('Uniform initial refinement followed by attributed mixed-clock parallel Adam.',
         'Uniform initial refinement followed by attributed native-clock parallel Adam.'),
        ('from lab.probe_allocation.variants import load as _load',
         'from lab.native_refine_overnight.algorithm import load as _load'),
        ("METHOD = 'N'", "METHOD = 'NR'"),
        ("    algorithm_str = {'S': 'mixed_clock_adam', 'N': 'native_clock_adam',\n"
         "                     'R': 'uniform_initial_refinement_mixed_clock_adam'}[METHOD]",
         "    algorithm_str = 'uniform_initial_refinement_native_clock_adam'"),
        (" / 'assets/rank4_compatible.py', METHOD)",
         " / 'assets/rank4_compatible.py')"),
    ]
    text = original.decode()
    for before, after in replacements:
        if text.count(before) != 1:
            raise ValueError('frozen N entry anchor is not unique: ' + before[:50])
        text = text.replace(before, after, 1)
    return text.encode()


def nr_members(original, parent_identity):
    members = dict(original)
    members.pop('SCIENTIFIC_IDENTITY.json')
    members['submission.py'] = entry_text(original['submission.py'])
    members[NEW_MODULE] = Path(__file__).with_name('algorithm.py').read_bytes()
    members['lab/native_refine_overnight/__init__.py'] = Path(__file__).with_name('__init__.py').read_bytes()
    hashes = {name: digest(value) for name, value in sorted(members.items())}
    identity = dict(schema='learn2design.native-refine-package.v1', method='NR',
        qualified=False, uploaded=False,
        source_sha256=digest(encoded(hashes)),
        parent=dict(method='N', zip_sha256=N_SHA256,
                    scientific_identity=parent_identity),
        algorithm_fork_sha256=digest(fork_text(original).encode()),
        correction_clock=dict(corrected=False, policy='native_global_scalar'),
        initial_refinement=dict(method='R', candidates=64, steps=24,
            evaluated_points=1536, return_state='best_points', main_moments='fresh'),
        historical_wallclock_equivalence=False,
        wrapper_changes=['native clock plus frozen R initial refinement'],
        members=hashes)
    members['SCIENTIFIC_IDENTITY.json'] = encoded(identity)
    return members, identity


def write_nr(path, members):
    with zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, value in sorted(members.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 9, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, value)


def prepare_packages(output: Path):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('package output already exists')
    n_data, original, n_identity = frozen_members()
    changed, nr_identity = nr_members(original, n_identity)
    output.mkdir(mode=0o700, parents=True)
    (output / 'N.zip').write_bytes(n_data)
    write_nr(output / 'NR.zip', changed)
    result = {}
    for method, identity in [('N', n_identity), ('NR', nr_identity)]:
        path = output / (method + '.zip')
        result[method] = dict(path=str(path), zip_sha256=digest(path.read_bytes()),
            scientific_identity=identity, fork_sha256=identity['algorithm_fork_sha256'])
    return result

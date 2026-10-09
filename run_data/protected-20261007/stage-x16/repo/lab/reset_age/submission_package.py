"""Build an unqualified portable draft without changing tested scientific bytes."""
import hashlib
import json
from pathlib import Path
import zipfile
from lab.public_reference.identity import ROOT, ASSETS, fingerprint, require_source
from lab.public_reference.runner import PACKAGES
from .mixed import fork_identity
from .submission_admission import require_science

ENTRY = '''"""Attributed parallel Adam with a fixed mixed correction-clock population."""
from pathlib import Path as _Path
import lab.reset_age.algorithm as _algorithm
import lab.reset_age.mixed as _mixed


class MyAlgorithm(_algorithm.FreshAlgorithm):
    algorithm_str = 'mixed_correction_clock_parallel_adam'

    def __init__(self):
        root = _Path(__file__).resolve().parent
        super().__init__(_mixed.load(root/'assets/rank4_compatible.py'))
'''

ATTRIBUTION = '''# Draft method provenance

This is a derivative research candidate, not an independently invented optimizer.
The inherited parallel Adam search architecture, donor transplantation, population
selection and kicks come from Imbernoulli/Learn2Design-2026:
https://github.com/Imbernoulli/Learn2Design-2026/blob/main/submission/parallel_adam_submission.py

The modification uses a fixed population of eight native-clock and eight
reset-age bias-correction chains, balanced within both native demes. The clock
intervention and shared observations are recorded in the unchanged scientific
modules included here. Public-API compatibility changes predate this intervention.
Data comes from the public Differometor-30k release; canonical donor metadata and
the reference source retain their recorded hashes in SCIENTIFIC_IDENTITY.json.

This archive is UNQUALIFIED. No efficacy, rank or submission-readiness claim is
made. The reference source and both bundled asset blobs were matched to public commit
8a9fa0f41bc922d88beeb007c6ac232a26eb4651, whose root MIT notice is included
in REFERENCE_LICENSE.txt. REFERENCE_PROVENANCE.json records the exact sources.
Final contribution review and performance/package qualification remain required. The inherited reference gain over submission48 is not
claimed as an improvement invented by us.
'''


def package_contents():
    require_science()
    require_source(fingerprint())
    members={'submission.py': ENTRY.encode(), 'ATTRIBUTION.md': ATTRIBUTION.encode(),
             'requirements.txt': ('\n'.join(PACKAGES)+'\n').encode(),
             'lab/__init__.py': b'', 'lab/reset_age/__init__.py': b'',
             'REFERENCE_LICENSE.txt': (ROOT/'lab/reset_age/reference_LICENSE.md').read_bytes(),
             'REFERENCE_PROVENANCE.json': (ROOT/'lab/reset_age/submission-provenance.json').read_bytes()}
    for name in ('state.py','patch.py','mixed.py','algorithm.py'):
        members['lab/reset_age/'+name]=(ROOT/'lab/reset_age'/name).read_bytes()
    for name in ('rank4_compatible.py','dataset.h5','canonical_index.npz'):
        members['assets/'+name]=(ASSETS/name).read_bytes()
    identity=dict(research_source=fingerprint(),qualified=False,
                  fork=fork_identity(ASSETS/'rank4_compatible.py'),
                  members={n:hashlib.sha256(b).hexdigest() for n,b in members.items()})
    members['SCIENTIFIC_IDENTITY.json']=(json.dumps(identity,indent=2)+'\n').encode()
    return members,identity


def build(output):
    output = Path(output)
    if output.exists():
        raise FileExistsError('draft archive already exists')
    members,identity=package_contents()
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            info=zipfile.ZipInfo(name,date_time=(2026,9,10,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=0o644 << 16
            archive.writestr(info,data)
    return dict(path=str(output.resolve()),sha256=hashlib.sha256(output.read_bytes()).hexdigest(),
                qualified=False,identity=identity)


def verify_run_package(row, output):
    archive=Path(output).with_suffix('.package.zip')
    evidence=row['submission_package']
    if row['method']!='rank4_mixed_age' or evidence['identity']['research_source']!=row['source']:
        raise ValueError('packaged candidate method/source mismatch')
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=evidence['sha256']:
        raise ValueError('packaged candidate archive changed')
    expected,identity=package_contents()
    if identity!=evidence['identity']:
        raise ValueError('packaged candidate differs from frozen scientific identity')
    with zipfile.ZipFile(archive) as z:
        if len(z.namelist())!=len(expected) or set(z.namelist())!=set(expected):
            raise ValueError('packaged candidate member set differs')
        for name,data in expected.items():
            if z.read(name)!=data:raise ValueError('packaged candidate bytes differ: '+name)
    return dict(passed=True,sha256=evidence['sha256'],checked_files=len(expected))


def load_for_run(output):
    import importlib.util
    output=Path(output)
    archive=output.with_suffix('.package.zip');directory=output.with_suffix('.package')
    evidence=build(archive)
    verify_run_package(dict(method='rank4_mixed_age',source=fingerprint(),submission_package=evidence),output)
    directory.mkdir(exist_ok=False)
    with zipfile.ZipFile(archive) as z:z.extractall(directory)
    spec=importlib.util.spec_from_file_location('exp112_submission',directory/'submission.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    algorithm=module.MyAlgorithm()
    return algorithm,algorithm.module,evidence

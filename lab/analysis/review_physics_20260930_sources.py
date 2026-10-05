"""Read-only source and literature receipt; never imports the simulator."""
import hashlib
import importlib.metadata
import json
import tarfile
from datetime import datetime, timezone
from pathlib import Path

OUT = Path('run_data/review-20260930/physics')
BUNDLE = Path('run_data/night-refine/prepared-eeae3efecbc5/source.tar.gz')
FROZEN = ['lab/night_refine/coupled.py', 'lab/night_refine/geometry.py',
          'lab/sunday_power/tangent_geometry.py']
INSTALLED = [
    '.venv/lib/python3.12/site-packages/differometor/components.py',
    '.venv/lib/python3.12/site-packages/differometor/utils.py',
    '.venv/lib/python3.12/site-packages/differometor/simulate.py',
    '.venv/lib/python3.12/site-packages/dfbench/problems/base_problem.py']
PAPERS = [
    ('Krenn/Drori/Adhikari', 'PhysRevX.15.021012',
     'https://journals.aps.org/prx/pdf/10.1103/PhysRevX.15.021012',
     'Published PDF; sections I-III, mechanism figures, appendix'),
    ('Kimble et al.', 'PhysRevD.65.022002',
     'https://arxiv.org/pdf/gr-qc/0008026',
     'Full author PDF; equations 18, 27, 58 and loss discussion'),
    ('Krenn et al.', 'PhysRevX.11.031044',
     'https://journals.aps.org/prx/pdf/10.1103/PhysRevX.11.031044',
     'Published PDF; graph reduction and conceptual understanding sections'),
    ('Dory et al.', 's41467-019-11343-1',
     'https://www.nature.com/articles/s41467-019-11343-1',
     'Publisher full text; fabricated devices, symmetry bound and spectra'),
    ('Ruiz-Gonzalez et al.', 'arXiv:2511.19364v1',
     'https://arxiv.org/html/2511.19364v1',
     'Author full text and https://github.com/artificial-scientist-lab/SPROUT; publication not verified')]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    frozen = []
    with tarfile.open(BUNDLE) as archive:
        for path in FROZEN:
            members = [m for m in archive.getmembers() if m.name.endswith(path)]
            assert len(members) == 1
            data = archive.extractfile(members[0]).read()
            current = Path(path).read_bytes()
            assert data == current
            frozen.append(dict(path=path, member=members[0].name,
                sha256=sha(data), byte_equal_current=True))
    versions = {d.metadata['Name']: d.version for d in importlib.metadata.distributions()
                if d.metadata['Name'].lower() in ('dfbench', 'differometor')}
    report = dict(created_utc=datetime.now(timezone.utc).isoformat(),
        frozen_bundle=str(BUNDLE), frozen_bundle_sha256=sha(BUNDLE.read_bytes()),
        frozen_source_files=frozen, installed_versions=versions,
        installed_source_files=[dict(path=p, sha256=sha(Path(p).read_bytes())) for p in INSTALLED],
        caveat='Installed simulator files establish local semantics only; exact executed remote simulator code identity was not replayed or verified.',
        analytic_phase_example=dict(wavelength_metres=1064e-9, frequency_hz=5000,
            F0=299792458/1064e-9, tuning_shift_degrees=180,
            normal_incidence_vacuum_sideband_residual_radians=2*3.141592653589793*5000/(299792458/1064e-9)),
        literature=[dict(authors=a, identity=i, actual_text_url=u, inspected_sections=s)
                    for a,i,u,s in PAPERS])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/'source-literature-receipt.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(dict(frozen_byte_equal=len(frozen), installed_versions=versions,
                         installed_files=len(INSTALLED)), indent=2))


if __name__ == '__main__':
    main()

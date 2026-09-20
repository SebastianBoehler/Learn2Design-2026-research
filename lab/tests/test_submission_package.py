"""The exact modified method can load outside the research checkout."""
import json
import subprocess
import sys
import zipfile


def test_draft_archive_imports_isolated_with_exact_science_and_fresh_state(tmp_path):
    from lab.reset_age.submission_package import build
    archive=tmp_path/'draft.zip'
    receipt=build(archive)
    assert receipt['qualified'] is False
    extracted=tmp_path/'extracted';extracted.mkdir()
    with zipfile.ZipFile(archive) as z:
        assert {'submission.py','requirements.txt','ATTRIBUTION.md','REFERENCE_LICENSE.txt',
                'REFERENCE_PROVENANCE.json'}<=set(z.namelist())
        assert z.read('REFERENCE_LICENSE.txt').startswith(b'MIT License')
        provenance=json.loads(z.read('REFERENCE_PROVENANCE.json'))
        assert provenance['reference_commit']=='8a9fa0f41bc922d88beeb007c6ac232a26eb4651'
        z.extractall(extracted)
    code='''import sys,json,inspect,hashlib
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import submission
from dfbench import OptimizationAlgorithm
classes=[c for _,c in inspect.getmembers(submission,inspect.isclass) if issubclass(c,OptimizationAlgorithm)]
assert len(classes)==1
a=classes[0]()
assert Path(a.inner.dataset_path).is_file()
identity=json.loads((Path(sys.argv[1])/'SCIENTIFIC_IDENTITY.json').read_text())
for name,digest in identity['members'].items():assert hashlib.sha256((Path(sys.argv[1])/name).read_bytes()).hexdigest()==digest
assert a.module.source_fork==identity['fork']
class BoundaryReached(Exception):pass
class ObjectiveBoundary:
 def set_space_mode(self,*a,**k):raise BoundaryReached()
for seed in (1,2):
 try:a.optimize(ObjectiveBoundary(),random_seed=seed)
 except BoundaryReached:pass
 else:raise AssertionError('public Objective was not used')
 if seed==1:first=a.inner;first._kick_sched_idx_d2=2
assert a.inner is not first and a.inner._kick_sched_idx_d2==0
print(json.dumps({'passed':True,'scope':'isolated CPU import, assets, source, public API entry and fresh state'}))
'''
    result=subprocess.run([sys.executable,'-I','-c',code,str(extracted)],cwd=tmp_path,
                          capture_output=True,text=True,check=True,timeout=60)
    assert json.loads(result.stdout)['passed']


def test_science_candidate_loads_packaged_entry_and_retains_verifiable_archive(tmp_path):
    from lab.reset_age.submission_package import load_for_run, verify_run_package
    from lab.public_reference.identity import fingerprint
    output=tmp_path/'rank4_mixed_age-result.json'
    algorithm,module,evidence=load_for_run(output)
    assert type(algorithm).__name__=='MyAlgorithm'
    assert str(tmp_path) in module.__file__
    row=dict(method='rank4_mixed_age',source=fingerprint(),submission_package=evidence)
    assert verify_run_package(row,output)['passed']
    row['submission_package']['sha256']='0'*64
    import pytest
    with pytest.raises(ValueError):verify_run_package(row,output)

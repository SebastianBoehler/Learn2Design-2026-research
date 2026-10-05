"""Exact N control and zero-evaluation construction of the missing NR cell."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

from lab.native_refine_overnight import package
from lab.native_refine_overnight.algorithm import ANCHOR, REFINEMENT, with_refinement


@pytest.fixture(scope='module')
def prepared(tmp_path_factory):
    output = tmp_path_factory.mktemp('native-refine') / 'packages'
    return output, package.prepare_packages(output)


def test_n_is_exact_frozen_control_and_nr_preserves_inherited_members(prepared):
    output, metadata = prepared
    assert (output / 'N.zip').read_bytes() == package.FROZEN_N.read_bytes()
    assert metadata['N']['zip_sha256'] == package.N_SHA256
    with zipfile.ZipFile(output / 'N.zip') as n, zipfile.ZipFile(output / 'NR.zip') as nr:
        added = set(nr.namelist()) - set(n.namelist())
        assert added == {package.NEW_MODULE, 'lab/native_refine_overnight/__init__.py'}
        changed = {name for name in n.namelist() if n.read(name) != nr.read(name)}
        assert changed == {'submission.py', 'SCIENTIFIC_IDENTITY.json'}
        assert len(nr.namelist()) == len(set(nr.namelist()))
        identity = json.loads(nr.read('SCIENTIFIC_IDENTITY.json'))
        assert identity == metadata['NR']['scientific_identity']
        assert identity['method'] == 'NR' and not identity['qualified']
        assert identity['parent']['zip_sha256'] == package.N_SHA256
        assert identity['correction_clock'] == dict(corrected=False, policy='native_global_scalar')
        assert identity['initial_refinement'] == dict(method='R', candidates=64, steps=24,
            evaluated_points=1536, return_state='best_points', main_moments='fresh')
        assert identity['members'] == {name: hashlib.sha256(nr.read(name)).hexdigest()
            for name in nr.namelist() if name != 'SCIENTIFIC_IDENTITY.json'}


def test_nr_fork_adds_only_refinement_before_fresh_main_moments(prepared):
    output, metadata = prepared
    with zipfile.ZipFile(output / 'N.zip') as n:
        members = {name: n.read(name) for name in n.namelist()}
    namespace = {'__name__': 'frozen_patch_test'}
    exec(compile(members['lab/reset_age/patch.py'], 'frozen-patch', 'exec'), namespace)
    native = namespace['source_text'](members['assets/rank4_compatible.py'].decode(), False)
    source = package.fork_text(members)
    assert source.replace(REFINEMENT, '', 1) == native
    assert source.count(REFINEMENT) == 1
    assert source.index(REFINEMENT) < source.index('        m = jnp.zeros_like(X)')
    assert 'CorrectionAge(B, corrected=False)' in source
    assert 'MixedCorrectionAge' not in source
    assert hashlib.sha256(source.encode()).hexdigest() == metadata['NR']['fork_sha256']
    ast.parse(source)
    with pytest.raises(ValueError, match='not unique'):
        with_refinement(native.replace(ANCHOR, '', 1))


@pytest.mark.parametrize('method', ['N', 'NR'])
def test_extracted_artifact_imports_and_constructs_without_objective(prepared, method, tmp_path):
    output, metadata = prepared
    with zipfile.ZipFile(output / (method + '.zip')) as archive:
        archive.extractall(tmp_path)
    script = '''
import importlib.util,json,pathlib,sys
root=pathlib.Path(sys.argv[1]).resolve()
sys.path.insert(0,str(root))
spec=importlib.util.spec_from_file_location('submission',root/'submission.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
algorithm=module.MyAlgorithm()
identity=json.loads((root/'SCIENTIFIC_IDENTITY.json').read_text())
assert module.METHOD==identity['method']
assert algorithm.algorithm.module.source_fork['correction_age_enabled'] is False
assert algorithm.algorithm.module.source_fork['fork_sha256']==identity['algorithm_fork_sha256']
assert algorithm.algorithm.used is False
assert algorithm.algorithm.inner.phase_log==[]
assert algorithm.algorithm.inner._resume_from is None
for name,item in sys.modules.items():
 if name=='lab' or name.startswith('lab.'):
  assert pathlib.Path(item.__file__).resolve().is_relative_to(root),name
print(json.dumps({'method':module.METHOD,'fork_sha256':identity['algorithm_fork_sha256'],'evaluations':0}))
'''
    run = subprocess.run([sys.executable, '-I', '-B', '-c', script, str(tmp_path)],
                         cwd=tmp_path, check=True, capture_output=True, text=True, timeout=60)
    receipt = json.loads(run.stdout.strip().splitlines()[-1])
    assert receipt == dict(method=method, fork_sha256=metadata[method]['fork_sha256'], evaluations=0)


def test_existing_output_and_corrupted_control_fail_closed(tmp_path, monkeypatch):
    with pytest.raises(FileExistsError):
        package.prepare_packages(tmp_path)
    damaged = tmp_path / 'damaged.zip'
    damaged.write_bytes(b'invalid frozen archive')
    monkeypatch.setattr(package, 'FROZEN_N', damaged)
    output = tmp_path / 'future-only'
    with pytest.raises(ValueError, match='archive SHA256'):
        package.prepare_packages(output)
    assert not output.exists()

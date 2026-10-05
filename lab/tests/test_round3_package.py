"""Protect frozen method identity and the isolated portable entry contract."""
import json
from pathlib import Path
import subprocess
import sys
import zipfile

import pytest

from lab.round3_package.build import FORKS, FROZEN, build


@pytest.fixture(scope='module', params=('R', 'S', 'N'))
def package(tmp_path_factory, request):
    directory = tmp_path_factory.mktemp('round3-package')
    return build(directory / 'draft.zip', method=request.param)


def test_bad_source_fails_before_producing_archive(tmp_path):
    bad = tmp_path / 'bad.zip'
    bad.write_bytes(b'not the registered scientific source')
    output = tmp_path / 'output.zip'
    with pytest.raises(ValueError, match='source archive differs'):
        build(output, bad)
    assert not output.exists()


def test_rebuild_is_deterministic_and_never_clobbers(package, tmp_path):
    other = build(tmp_path / 'rebuild.zip', method=package['identity']['method'])
    assert other['sha256'] == package['sha256']
    with pytest.raises(FileExistsError):
        build(package['path'])


def test_scientific_dependencies_are_original_bytes(package):
    with zipfile.ZipFile(package['path']) as draft, zipfile.ZipFile(FROZEN) as frozen:
        assert draft.read('lab/probe_allocation/variants.py') == frozen.read(
            'repo/lab/probe_allocation/variants.py')
        identity = json.loads(draft.read('SCIENTIFIC_IDENTITY.json'))
        assert identity['algorithm_fork_sha256'] == FORKS[identity['method']]
        assert identity['qualified'] is False
        assert identity['historical_wallclock_equivalence'] is False
        for name in identity['members']:
            original = 'package/' + name if name.startswith('assets/') else 'repo/' + name
            if original in frozen.namelist():
                assert draft.read(name) == frozen.read(original)


def test_isolated_import_fork_and_fresh_instance(package, tmp_path):
    with zipfile.ZipFile(package['path']) as archive:
        archive.extractall(tmp_path)
    script = '''
import inspect,json,sys
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path.cwd()))
import dfbench,submission,jax
from lab.public_reference import screen_audit
classes=[c for c in vars(submission).values() if inspect.isclass(c)
         and c.__module__=='submission' and issubclass(c,dfbench.OptimizationAlgorithm)]
assert len(classes)==1
a,b=classes[0](),classes[0]()
assert a.algorithm.inner is not b.algorithm.inner
assert jax.config.jax_enable_x64
assert a.algorithm.module.source_fork['fork_sha256']==EXPECTED
assert Path(screen_audit.__file__).resolve().is_relative_to(Path.cwd())
assert Path(a.algorithm.inner.dataset_path).is_file()
print(json.dumps(a.algorithm.module.source_fork,sort_keys=True))
a.algorithm=SimpleNamespace(phase_log=['warmstart_failed: package test'],
                            optimize=lambda *args, **kw: None)
try:
    a.optimize(None)
except RuntimeError as error:
    assert 'warmstart_failed' in str(error)
else:
    raise AssertionError('declared phase failure was swallowed')
'''.replace('EXPECTED', repr(package['identity']['algorithm_fork_sha256']))
    completed = subprocess.run([sys.executable, '-I', '-c', script], cwd=tmp_path,
                               capture_output=True, text=True, timeout=60)
    assert completed.returncode == 0, completed.stdout + completed.stderr
    assert json.loads(completed.stdout)['fork_sha256'] == package['identity']['algorithm_fork_sha256']

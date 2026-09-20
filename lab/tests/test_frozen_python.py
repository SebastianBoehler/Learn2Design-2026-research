"""Retained validators must resolve transitive imports from their own archive."""
import hashlib
import tarfile
import pytest


def test_transitive_import_uses_verified_snapshot(tmp_path):
    from lab.analysis.frozen_python import run
    paths={'lab/__init__.py':'', 'lab/only_in_snapshot.py':'VALUE = 42\n',
           'lab/validator.py':'from lab.only_in_snapshot import VALUE\n'}
    for name, source in paths.items():
        p=tmp_path/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(source)
    archive=tmp_path/'snapshot.tar.gz'
    with tarfile.open(archive,'w:gz') as t:
        for name in paths:t.add(tmp_path/name,arcname=name)
    manifest={n:hashlib.sha256((tmp_path/n).read_bytes()).hexdigest() for n in paths}
    digest=hashlib.sha256(archive.read_bytes()).hexdigest()
    assert run(archive,manifest,digest,'from lab.validator import VALUE; print(VALUE)').stdout.strip()=='42'
    with pytest.raises(ValueError,match='archive'):
        run(archive,manifest,'0'*64,'raise AssertionError()')
    manifest['lab/only_in_snapshot.py']='0'*64
    with pytest.raises(ValueError,match='member'):
        run(archive,manifest,digest,'raise AssertionError()')

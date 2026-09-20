"""Promotion review rejects changed workspace files without writing to them."""
import importlib.util
from pathlib import Path
import hashlib
import pytest


def helper():
    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location(
        'exp112_preparation', root/'run_data/exp112/verify_preparation.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_review_preserves_conflicting_workspace_edits(tmp_path):
    module = helper()
    current, prepared = tmp_path/'current', tmp_path/'prepared'
    for root in (current, prepared):
        (root/'lab/reset_age').mkdir(parents=True)
    name = 'lab/reset_age/deploy.py'
    (current/name).write_bytes(b'original')
    (prepared/name).write_bytes(b'prepared')
    changes = [dict(path=name,
                    original_sha256=hashlib.sha256(b'original').hexdigest(),
                    prepared_sha256=hashlib.sha256(b'prepared').hexdigest())]
    assert module.review_changes(current, prepared, changes) == [name]
    (current/name).write_bytes(b'another task changed this')
    with pytest.raises(ValueError, match='workspace changed'):
        module.review_changes(current, prepared, changes)
    assert (current/name).read_bytes() == b'another task changed this'
    assert (prepared/name).read_bytes() == b'prepared'


def test_preparation_cannot_introduce_a_missing_source_file(tmp_path):
    module = helper()
    changes = [dict(path='lab/reset_age/new.py', original_sha256=None,
                    prepared_sha256=None)]
    with pytest.raises(ValueError, match='prepared source missing'):
        module.review_changes(tmp_path, tmp_path, changes)

"""Only exact preparation metadata hunks can be excluded from reuse detection."""
import difflib
import importlib.util
from pathlib import Path
import pytest


def test_metadata_patch_exception_rejects_an_extra_reuse_reference(tmp_path):
    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location(
        'exp112_patch_audit', root/'run_data/exp112/patch_freshness.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    before, after = '{}\n', '{"393": "fresh-base"}\n'
    patch = tmp_path/'prepared.patch'
    patch.write_text(''.join(difflib.unified_diff(before.splitlines(True), after.splitlines(True),
        fromfile='a/lab/reset_age/bases.json', tofile='b/lab/reset_age/bases.json')))
    assert module.inspect_metadata_patch(patch, before, after, ['fresh-base'])['passed']
    patch.write_text(patch.read_text() + '\n+ prior_result = "fresh-base"\n')
    with pytest.raises(ValueError, match='outside the exact metadata hunk'):
        module.inspect_metadata_patch(patch, before, after, ['fresh-base'])

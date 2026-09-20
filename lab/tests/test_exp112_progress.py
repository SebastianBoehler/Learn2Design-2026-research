"""Prospective monitoring must not adopt the running development campaign."""
import importlib.util
from pathlib import Path
import pytest


def test_exp109_capture_cannot_be_validated_as_exp112(tmp_path):
    root = Path(__file__).resolve().parents[2]
    spec = importlib.util.spec_from_file_location(
        'exp112_progress', root/'run_data/exp112/validate_progress.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    output = tmp_path/'validation.json'
    with pytest.raises(ValueError, match='both exact EXP112'):
        module.validate(root/'run_data/exp109/scoring-start-capture-20260910-130739.json', 1, output)
    assert not output.exists()

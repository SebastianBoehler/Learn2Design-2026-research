"""Verify the separately frozen binding repair and its unchanged science boundary."""
import json
from pathlib import Path
from types import ModuleType

import pytest

ROOT=Path(__file__).resolve().parents[2]/'run_data/october2-20261002'


def load(path):
    module=ModuleType('amendment_test');module.__file__=str(path)
    exec(compile(path.read_bytes(),str(path),'exec'),module.__dict__)
    return module


def test_repair_is_denied_without_specific_approval_and_fits_original_cap():
    parent=ROOT/'frozen-four-v4';root=ROOT/'binding-amendment-two'
    contract=load(root/'repo/lab/october2_campaign/deployment.py')
    contract.verify_source(root)
    plan=json.loads((root/'plan.json').read_text())
    contract.validate_plan(plan)
    if not json.loads((root/'authorization.json').read_text())['authorized']:
        with pytest.raises(ValueError,match='authorization missing'):contract.controls(root)
    assert set(plan['lanes'])=={'SG','NP'}
    assert plan['resources']['aggregate_maximum_gpu_seconds']==155972
    assert 104040+51900+32==155972<216000
    old=json.loads((parent/'plan.json').read_text())
    assert plan['packages']==old['packages']
    for arm,row in plan['assignments'].items():assert row==old['assignments'][arm]
    assert all(row['stop_seconds']==14400 for row in plan['assignments'].values() if not row['qualification'])


def test_allocated_step_and_infrastructure_disable_binding_without_expanding_gpu_count():
    root=ROOT/'binding-amendment-two'
    driver=(root/'repo/lab/october2_campaign/driver.py').read_text()
    infra=(root/'infra-smoke/control/job.sbatch').read_text()
    for source in (driver,infra):
        assert '--gpu-bind=none' in source
        assert '--gpus-per-task=1' in source
        assert '--gpu-bind=single:1' not in source
    worker=(root/'repo/lab/october2_campaign/worker.py').read_text()
    assert worker.index("'visibility-before-import.json'")<worker.index("submission = load_file")<worker.index('context.prepare(')
    validator=(root/'repo/lab/october2_campaign/validation.py').read_text()
    assert "'visibility-before-import.json'" in validator

"""Physical power grouping agrees with the evaluator; held-out groups stay sealed."""
import json
from pathlib import Path
import numpy as np
import pytest
from differometor.components import EPSILON_0C
from differometor.utils import calculate_powers
from lab.surrogate_pilot.data import power_ratios


def test_power_groups_match_evaluator():
    powers = np.array([1.,4.,3.,2.,8.,5.,6.,7.,2.,6.,3.,4.,9.,10.])[:,None]
    metadata = [np.array([13]),np.arange(8,12),np.arange(8),np.array([12])]
    thresholds = dict(hard=20.,soft=10.,detector=100.)
    expected = calculate_powers(np.sqrt(powers/(0.5*EPSILON_0C)),*metadata)
    expected = np.array([float(np.max(v))/thresholds[k] for v,k in zip(expected,thresholds)])
    np.testing.assert_allclose(power_ratios(powers,metadata,thresholds),expected,rtol=2e-6)


def test_prepared_split_and_role_contract():
    root=Path(__file__).resolve().parents[2]/'run_data/exp099/input-transfer'
    if not (root/'data.npz').exists(): pytest.skip('local frozen corpus bundle unavailable')
    data=np.load(root/'data.npz');meta=json.loads((root/'manifest.json').read_text())
    assert meta['split_counts']==[4823,1585,1397]
    assert len(set(meta['topologies']))==4
    assert meta['objective_evaluations']==0
    assert meta['ancestry_gate']=='every recorded parent exists and has same topology'
    for key in ['raw','physical','y']:
        assert np.isfinite(data[key]).all()
    assert all(x<=1 for x in meta['max_power_ratios'])
    assert data['physical'].shape[1]>data['raw'].shape[1]


def test_pilot_allocation_is_bounded(tmp_path):
    from lab.surrogate_pilot.plan import prepare_plan
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp099-test')
    spec=prepare_plan(tmp_path,remote,'exp099-test-science','a'*64)
    assert spec.gpus==1 and spec.time_limit=='00:55:00'
    assert b'lab.surrogate_pilot.bootstrap' in (tmp_path/'job.sbatch').read_bytes()

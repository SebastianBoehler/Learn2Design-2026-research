"""Source identity and absence of probe/state mutation for the explicit control."""
import hashlib
import json
from types import SimpleNamespace

import numpy as np
import pytest

from lab.final_round_sg.algorithm import fork_text, load as sparse_load
from lab.final_round_no_probe.algorithm import Policy, load

REFERENCE = 'run_data/exp092/reference/rank4_compatible.py'


def test_no_probe_preserves_all_passed_state_and_performs_no_objective_work(tmp_path):
    policy = Policy(tmp_path/'method-state',{},False)
    arrays = [np.arange(6.).reshape(2,3)+i for i in range(5)]
    X,m,v,best_x,best_merit = arrays
    copies = [a.copy() for a in arrays]
    obj = SimpleNamespace(time_elapsed=12961.)
    state = SimpleNamespace()
    output = policy.boundary(obj,state,X,m,v,best_x,best_merit,{1},np.array([1,2]),123,8)
    policy.next_update(obj,state,X,m,v,None,None,124,124,None,None,best_x,best_merit)
    assert all(actual is original for actual,original in zip(output,arrays[:3]))
    for actual,expected in zip(arrays,copies):
        np.testing.assert_array_equal(actual,expected)
    assert vars(state) == {} and policy.model is None and not policy.directory.exists()
    policy.finalize(obj)
    receipt = json.loads((policy.directory/'summary.json').read_text())
    assert receipt['method'] == 'NP' and receipt['probe_disabled']
    assert receipt['mechanism_executed']
    assert receipt['actual_models'] == receipt['actual_trials'] == receipt['accepted'] == 0
    assert [x['threshold'] for x in receipt['skipped_probes']] == [7200.,10800.,12960.]


def test_qualification_records_hook_execution_without_model(tmp_path):
    policy = Policy(tmp_path/'qualification',{},True)
    assert policy.thresholds == (30.,60.,90.)
    X = np.zeros((1,2))
    assert not policy.report()['mechanism_executed']
    policy.boundary(SimpleNamespace(time_elapsed=91.),None,X,X,X,None,None,None,None,7,1)
    assert not policy.report()['mechanism_executed']
    policy.next_update()
    assert policy.report()['mechanism_executed'] and policy.report()['qualification']
    assert policy.model is None


def test_loader_retains_fork_identity_and_isolated_policy(tmp_path):
    twin = load(REFERENCE)
    original = sparse_load(REFERENCE)
    assert twin.module.source_fork['fork_sha256'] == original.module.source_fork['fork_sha256']
    from pathlib import Path
    expected = hashlib.sha256(fork_text(Path(REFERENCE).read_text()).encode()).hexdigest()
    assert twin.module.source_fork['fork_sha256'] == expected
    assert twin.module.source_fork['method'] == 'NP'
    assert original.module.source_fork['method'] == 'SG'
    assert twin.module.source_fork['correction_age_enabled'] is False
    assert twin.get_execution_evidence()['probe_disabled']
    with pytest.raises(ValueError,match='explicit evidence directory'):
        twin.optimize(SimpleNamespace())
    twin.set_evidence_directory(tmp_path/'state')
    twin.set_qualification_mode()
    assert twin.get_execution_evidence()['qualification']
    with pytest.raises(ValueError,match='undeclared'):
        twin.optimize(SimpleNamespace(),init_params=np.zeros(2))
    (tmp_path/'state').mkdir()
    with pytest.raises(FileExistsError,match='must be new'):
        twin.optimize(SimpleNamespace())

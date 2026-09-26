"""Freeze the prospective public pair and its zero-evaluation identity."""
import json
import pytest

from lab.fresh_pair.protocol import assignment, require_base, BASE_HASH, ROOT


def test_registered_pair_and_base():
    first, second = assignment(0), assignment(1)
    assert (first['method'], second['method']) == ('FIXED_U', 'NATIVE_N')
    assert first['topology_seed'] == second['topology_seed'] == 427
    assert first['optimizer_seed'] == second['optimizer_seed'] == 200109
    assert first['proposal_seed'] == second['proposal_seed'] == 201109
    assert first['seconds'] == second['seconds'] == 14400
    require_base(dict(base_hash=BASE_HASH, topology_seed=427))
    with pytest.raises(ValueError):
        require_base(dict(base_hash='0' * 64, topology_seed=427))
    with pytest.raises(ValueError):
        assignment(2)


def test_reserved_case_excluded_from_prior_audit():
    prior = json.loads((ROOT / 'lab/next_search/prior.json').read_text())
    assert BASE_HASH not in prior['base_hashes']
    assert 'DBGCCDHAB-LSSLLLDLLSLL' not in prior['topologies']
    assert prior['seed_matches'] == []

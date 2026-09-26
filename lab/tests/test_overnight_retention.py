"""The retrieval boundary accepts only registered, successful allocations."""
import json

import pytest

from lab.overnight_wave import retention


def test_only_registered_arms_can_be_captured():
    case, deployment, remote, key, job = retention.registered(0, False)
    assert case['method'] == 'PORTFOLIO'
    assert key == 'arm-0'
    assert job == deployment['jobs'][key]
    assert remote.name == deployment['name']
    with pytest.raises(ValueError, match='unregistered'):
        retention.registered(0, True)
    with pytest.raises(ValueError, match='unregistered'):
        retention.registered(9, False)


def test_terminal_requires_exact_success_identity(monkeypatch):
    monkeypatch.setattr(retention, 'ssh', lambda command:
        b'2913782|gfh527|gehler|galvani|COMPLETED|0:0\n')
    retention.terminal('2913782')
    with pytest.raises(ValueError, match='no successful terminal'):
        retention.terminal('2913783')
    monkeypatch.setattr(retention, 'ssh', lambda command:
        b'2913782|gfh527|gehler|galvani|FAILED|1:0\n')
    with pytest.raises(ValueError, match='no successful terminal'):
        retention.terminal('2913782')

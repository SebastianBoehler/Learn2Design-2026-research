from __future__ import annotations

from datetime import UTC, datetime, timedelta
import json
from pathlib import Path

import pytest

from lab.campaigns.durable_json import write_json_durable
from lab.experiments.exp076 import orchestrate, pod_contract, provider, resource
from lab.tests.exp076_test_data import Clock as _Clock
from lab.tests.exp076_test_data import pod as _pod


def test_creation_invalid_response_runs_exact_name_reconciliation(monkeypatch: pytest.MonkeyPatch) -> None:
    reconciled: list[bool] = []
    monkeypatch.setattr(provider, "live_gate", lambda: {"available_data_centers": ["EUR-IS-3"]})
    monkeypatch.setattr(provider, "command", lambda _argv, timeout: "[]")
    monkeypatch.setattr(
        provider,
        "_cleanup_creation_timeout",
        lambda **_kwargs: reconciled.append(True) or "pod-exp076",
    )

    with pytest.raises(RuntimeError, match="no exact ID") as raised:
        provider.create_exact()
    assert reconciled == [True]
    assert raised.value.resource_cleanup_confirmed is True
    assert raised.value.cleaned_resource_id == "pod-exp076"


def test_creation_timeout_deletes_exact_pod_that_appears_after_first_poll(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    listings = [[], [_pod()], [_pod()], []]
    calls: list[list[str]] = []
    bound: list[dict[str, object]] = []

    def command(argv: list[str], timeout: float) -> str:
        calls.append(argv)
        if argv[1:3] == ["pod", "create"]:
            raise TimeoutError("ambiguous create response")
        if argv[1:] == ["pod", "list", "--all"]:
            return json.dumps(listings.pop(0))
        if argv[1:3] == ["pod", "delete"]:
            assert bound and bound[0]["pod_id"] == "pod-exp076"
            return "{}"
        raise AssertionError(argv)

    monkeypatch.setattr(provider, "live_gate", lambda: {"available_data_centers": ["EUR-IS-3"]})
    monkeypatch.setattr(provider, "command", command)
    monkeypatch.setattr(provider, "time", clock)

    with pytest.raises(TimeoutError, match="ambiguous create response") as raised:
        provider.create_exact(on_created=bound.append)

    assert ["runpodctl", "pod", "delete", "pod-exp076"] in calls
    assert calls.count(["runpodctl", "pod", "list", "--all"]) == 4
    assert bound[0]["pod_name"] == resource.POD_NAME
    assert bound[0]["live_gate_at_launch"] == {"available_data_centers": ["EUR-IS-3"]}
    assert raised.value.resource_cleanup_confirmed is True
    assert raised.value.cleaned_resource_id == "pod-exp076"
    assert set(bound[0]) == {
        "pod_id",
        "pod_name",
        "provider_created_at",
        "provider_terminate_after",
        "live_gate_at_launch",
    }


def test_creation_invalid_json_fails_closed_after_bounded_empty_polling(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    list_queries = 0

    def command(argv: list[str], timeout: float) -> str:
        nonlocal list_queries
        if argv[1:3] == ["pod", "create"]:
            return "not-json"
        assert argv[1:] == ["pod", "list", "--all"]
        list_queries += 1
        return "[]"

    monkeypatch.setattr(provider, "live_gate", lambda: {"available_data_centers": ["EUR-IS-3"]})
    monkeypatch.setattr(provider, "command", command)
    monkeypatch.setattr(provider, "time", clock)

    with pytest.raises(provider.CreationReconciliationError, match="could not prove absence") as raised:
        provider.create_exact()
    assert raised.value.cleanup_permitted is False
    assert list_queries > 1


def test_creation_reconciliation_preserves_ambiguous_exact_name_matches(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[list[str]] = []

    def command(argv: list[str], timeout: float) -> str:
        calls.append(argv)
        if argv[1:3] == ["pod", "create"]:
            return "[]"
        assert argv[1:] == ["pod", "list", "--all"]
        return json.dumps([_pod("first"), _pod("second")])

    monkeypatch.setattr(provider, "live_gate", lambda: {"available_data_centers": ["EUR-IS-3"]})
    monkeypatch.setattr(provider, "command", command)

    with pytest.raises(provider.CreationReconciliationError, match="ambiguous"):
        provider.create_exact()
    assert not any(argv[1:3] == ["pod", "delete"] for argv in calls)


def test_wait_exact_retries_provider_and_ssh_errors_within_budget(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    provider_queries = 0
    ssh_queries = 0

    def command(argv: list[str], timeout: float) -> str:
        nonlocal provider_queries
        assert argv[1:3] == ["pod", "get"]
        provider_queries += 1
        if provider_queries == 1:
            raise RuntimeError("transient provider reset")
        return json.dumps(_pod())

    def ssh(*_args, **_kwargs) -> str:
        nonlocal ssh_queries
        ssh_queries += 1
        if ssh_queries == 1:
            raise RuntimeError("transient SSH reset")
        return f"{resource.GPU_ID}, 81559"

    monkeypatch.setattr(provider, "command", command)
    monkeypatch.setattr(provider, "ssh", ssh)
    monkeypatch.setattr(provider, "time", clock)

    assert provider.wait_exact("pod-exp076", {"EUR-IS-3"}, timeout_seconds=30)["id"] == "pod-exp076"
    assert (provider_queries, ssh_queries) == (3, 2)


@pytest.mark.parametrize("failure", ["terminal-runtime", "terminal-desired", "contract", "gpu"])
def test_wait_exact_immediately_rejects_proven_terminal_or_identity_drift(
    monkeypatch: pytest.MonkeyPatch,
    failure: str,
) -> None:
    clock = _Clock()
    observed = _pod(runtime="stopped") if failure == "terminal-runtime" else _pod()
    expected: type[Exception] = RuntimeError
    match = "terminated before readiness"
    if failure == "terminal-desired":
        observed["runtimeStatus"] = ""
        observed["desiredStatus"] = "EXITED"
    elif failure == "contract":
        observed["machine"]["secureCloud"] = False
        expected = pod_contract.PodContractMismatch
        match = "secureCloud"
    elif failure == "gpu":
        match = "differs from exact EXP-076 GPU"

    monkeypatch.setattr(provider, "command", lambda _argv, timeout: json.dumps(observed))
    monkeypatch.setattr(provider, "ssh", lambda *_args, **_kwargs: "NVIDIA A100-SXM4-80GB, 81559")
    monkeypatch.setattr(provider, "time", clock)

    with pytest.raises(expected, match=match):
        provider.wait_exact("pod-exp076", {"EUR-IS-3"}, timeout_seconds=30)
    assert clock.now == 0


def test_wait_exact_bounds_retries_of_persistent_provider_errors(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    clock = _Clock()
    queries = 0

    def unavailable(_argv: list[str], timeout: float) -> str:
        nonlocal queries
        queries += 1
        raise RuntimeError("provider unavailable")

    monkeypatch.setattr(provider, "command", unavailable)
    monkeypatch.setattr(provider, "time", clock)

    with pytest.raises(TimeoutError, match="last transient error: provider unavailable"):
        provider.wait_exact("pod-exp076", {"EUR-IS-3"}, timeout_seconds=6)
    assert (queries, clock.now) == (2, 6)


def test_creation_binds_exact_id_before_readiness(monkeypatch: pytest.MonkeyPatch) -> None:
    bound: list[dict[str, object]] = []
    deleted: list[str] = []
    monkeypatch.setattr(provider, "live_gate", lambda: {"available_data_centers": ["EUR-IS-3"]})
    monkeypatch.setattr(provider, "command", lambda _argv, timeout: json.dumps({"id": "pod-exp076"}))

    def fail_readiness(*_args, **_kwargs):
        assert bound and bound[0]["pod_id"] == "pod-exp076"
        raise TimeoutError("not ready")

    monkeypatch.setattr(provider, "wait_exact", fail_readiness)
    monkeypatch.setattr(provider, "delete_exact", deleted.append)

    with pytest.raises(TimeoutError, match="not ready") as raised:
        provider.create_exact(on_created=bound.append)

    assert deleted == ["pod-exp076"]
    assert raised.value.resource_cleanup_confirmed is True
    assert raised.value.cleaned_resource_id == "pod-exp076"


def test_readiness_failure_records_provider_confirmed_cleanup_as_terminal(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    now = datetime.now(UTC)
    campaign_path = tmp_path / "campaign.json"
    audit_path = tmp_path / "authority_audit.json"
    write_json_durable(audit_path, {"status": "passed"})
    write_json_durable(
        campaign_path,
        {
            "schema_version": 1,
            "experiment": "EXP-076-naadam-baseline",
            "status": "local_preflight_passed",
            "campaign_source_fingerprint": "a" * 64,
            "authority_audit_sha256": "audit-hash",
            "resource": {"pod_id": None, "pod_name": None},
            "result_manifest": {},
            "failure_artifact_manifest": {},
        },
    )
    record = {
        "pod_id": "pod-exp076",
        "pod_name": resource.POD_NAME,
        "provider_created_at": now.isoformat(),
        "provider_terminate_after": (now + timedelta(seconds=5_700)).isoformat(),
        "live_gate_at_launch": {"available_data_centers": ["EUR-IS-3"]},
    }

    def fail_after_cleanup(*, on_created):
        on_created(record)
        error = TimeoutError("readiness failed after confirmed deletion")
        error.resource_cleanup_confirmed = True
        error.cleaned_resource_id = "pod-exp076"
        raise error

    deleted: list[str] = []
    monkeypatch.setattr(orchestrate, "CAMPAIGN", campaign_path)
    monkeypatch.setattr(orchestrate, "AUDIT", audit_path)
    monkeypatch.setattr(orchestrate, "require_source", lambda source: source)
    monkeypatch.setattr(orchestrate, "sha256", lambda _path: "audit-hash")
    monkeypatch.setattr(orchestrate.provider, "create_exact", fail_after_cleanup)
    monkeypatch.setattr(orchestrate.provider, "delete_exact", deleted.append)

    with pytest.raises(TimeoutError, match="confirmed deletion"):
        orchestrate.launch(campaign_path)

    ledger = orchestrate.read_json(campaign_path)
    assert ledger["status"] == "failed"
    assert ledger["resource_cleanup_confirmed"] is True
    assert ledger["cleanup_permitted"] is False
    assert deleted == []

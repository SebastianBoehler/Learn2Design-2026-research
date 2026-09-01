from __future__ import annotations

from datetime import UTC, datetime
import json

import pytest

from lab.experiments.exp076 import pod_contract, provider, resource
from lab.tests.exp076_test_data import offer as _offer
from lab.tests.exp076_test_data import pod as _pod


def test_h100_window_and_manifest_pinned_image_fit_cap() -> None:
    assert resource.GPU_ID == "NVIDIA H100 80GB HBM3"
    assert resource.GPU_RATE == 3.29
    assert resource.POD_WINDOW_SECONDS == 5_700
    assert resource.IMAGE == ("runpod/base@sha256:994db8991ce40574f9ca83d24bb88c5b1fabb0581fd6fea62254e3762306e980")
    assert resource.maximum_campaign_cost() == pytest.approx(5.217842465753424)
    assert resource.maximum_campaign_cost() <= resource.MAXIMUM_COST


def test_live_gate_ignores_historical_stopped_pods_and_preserves_floor() -> None:
    gate = resource.validate_live_gate(
        {"clientBalance": 16.7680913885, "currentSpendPerHr": 0.03},
        [_offer()],
        [_pod("historical", runtime="stopped", name="unrelated-stopped")],
    )

    assert gate["active_pod_count"] == 0
    assert gate["available_data_centers"] == ["EUR-IS-3"]
    assert gate["total_exposure"] == pytest.approx(5.265342465753424)
    assert gate["projected_balance"] == pytest.approx(11.502748922746576)


def test_live_gate_caps_total_campaign_and_ambient_exposure() -> None:
    boundary_rate = (resource.MAXIMUM_COST - resource.maximum_campaign_cost()) * 3600 / resource.POD_WINDOW_SECONDS
    boundary = resource.validate_live_gate({"clientBalance": 50.0, "currentSpendPerHr": boundary_rate}, [_offer()], [])
    assert boundary["total_exposure"] == pytest.approx(5.50)

    with pytest.raises(RuntimeError, match="total exposure"):
        resource.validate_live_gate(
            {"clientBalance": 50.0, "currentSpendPerHr": boundary_rate + 1e-6},
            [_offer()],
            [],
        )


def test_live_gate_fails_closed_on_active_pod_price_or_balance() -> None:
    user = {"clientBalance": 16.7680913885, "currentSpendPerHr": 0.03}
    with pytest.raises(RuntimeError, match="zero active pods"):
        resource.validate_live_gate(user, [_offer()], [_pod(name="unrelated-active")])
    wrong_price = _offer() | {"securePricePerHr": 3.28}
    with pytest.raises(RuntimeError, match="price or stock"):
        resource.validate_live_gate(user, [wrong_price], [])
    with pytest.raises(RuntimeError, match="balance floor"):
        resource.validate_live_gate({"clientBalance": 9.0, "currentSpendPerHr": 0.03}, [_offer()], [])


def test_live_gate_rejects_reusing_campaign_name_even_when_stopped() -> None:
    with pytest.raises(RuntimeError, match="reserved pod name"):
        resource.validate_live_gate(
            {"clientBalance": 16.7680913885, "currentSpendPerHr": 0.03},
            [_offer()],
            [_pod(runtime="stopped")],
        )


def test_create_arguments_freeze_security_image_cuda_centers_and_deadline() -> None:
    deadline = datetime(2026, 9, 1, 20, 0, tzinfo=UTC)
    argv = resource.create_arguments(deadline, ["EUR-IS-3"])

    def value(flag: str) -> str:
        return argv[argv.index(flag) + 1]

    assert value("--cloud-type") == "SECURE"
    assert value("--gpu-id") == resource.GPU_ID
    assert value("--gpu-count") == "1"
    assert value("--image") == resource.IMAGE
    assert value("--min-cuda-version") == "13.0"
    assert value("--data-center-ids") == "EUR-IS-3"
    assert value("--volume-in-gb") == "0"
    assert value("--terminate-after") == "2026-09-01T20:00:00Z"
    assert "--docker-args" not in argv


def test_pod_contract_requires_complete_exact_secure_h100() -> None:
    pod_contract.require_exact_running_pod(_pod(), "pod-exp076", {"EUR-IS-3"})
    drifted = _pod()
    drifted["machine"]["secureCloud"] = False
    with pytest.raises(pod_contract.PodContractMismatch, match="secureCloud"):
        pod_contract.require_exact_running_pod(drifted, "pod-exp076", {"EUR-IS-3"})


def test_provider_live_gate_queries_all_pods(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[list[str]] = []

    def command(argv: list[str], timeout: float) -> str:
        calls.append(argv)
        if argv[-1] == "--help":
            return "--terminate-after"
        if argv[1:] == ["user"]:
            return json.dumps({"clientBalance": 16.7680913885, "currentSpendPerHr": 0.03})
        if argv[1:3] == ["gpu", "list"]:
            return json.dumps([_offer()])
        if argv[1:] == ["pod", "list", "--all"]:
            return "[]"
        raise AssertionError(argv)

    monkeypatch.setattr(provider, "command", command)
    provider.live_gate()

    assert ["runpodctl", "pod", "list", "--all"] in calls


def test_delete_exact_does_not_mistake_stopped_pod_for_absence(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    events: list[list[str]] = []
    listings = [json.dumps([_pod(runtime="stopped")]), "[]"]

    def command(argv: list[str], timeout: float) -> str:
        events.append(argv)
        if argv[1:3] == ["pod", "get"]:
            raise RuntimeError("stopped pod unavailable through get")
        if argv[1:] == ["pod", "list", "--all"]:
            return listings.pop(0)
        if argv[1:3] == ["pod", "delete"]:
            return "{}"
        raise AssertionError(argv)

    monkeypatch.setattr(provider, "command", command)
    monkeypatch.setattr(provider.time, "sleep", lambda _seconds: None)
    provider.delete_exact("pod-exp076")

    assert ["runpodctl", "pod", "delete", "pod-exp076"] in events
    assert events.count(["runpodctl", "pod", "list", "--all"]) == 2


def test_adoption_checks_all_pods_and_rejects_stopped_exact_id(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[list[str]] = []

    def command(argv: list[str], timeout: float) -> str:
        calls.append(argv)
        assert argv == ["runpodctl", "pod", "list", "--all"]
        return json.dumps([_pod(runtime="stopped")])

    monkeypatch.setattr(provider, "command", command)
    with pytest.raises(RuntimeError, match="stopped or terminated"):
        provider.adopt_exact("pod-exp076", frozenset({"EUR-IS-3"}))
    assert calls == [["runpodctl", "pod", "list", "--all"]]

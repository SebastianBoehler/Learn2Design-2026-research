"""Idea lineage tree: append-only events, lineage, closing rules, code identity."""
import pytest

from lab.agentkit import ideas as I
from lab.agentkit import paths as P
from lab.agentkit import taxonomy as T
from lab.tests.agentkit_fixtures import labdata  # noqa: F401


def test_new_tree_and_append_only(labdata, tmp_path):  # noqa: F811
    m = tmp_path / "m.py"
    m.write_text("def search(ctx):\n    pass\n")
    a = I.new("racing on PE", "PE ranking deepens the screen", ["objective-shaping"], method=m)
    b = I.new("child", "finer lambda", ["objective-shaping"], parents=[a])
    ns = I.nodes()
    assert ns[a]["parents"] == ["i000"] and ns[b]["parents"] == [a]
    assert ns[a]["method"]["sha256"] and ns[a]["method"]["tracked"] is False
    assert I.depth(ns, b) == 2
    lines = I.tree_lines(ns)
    assert lines[0].startswith("i000") and any("child" in l for l in lines)
    before = P.IDEAS.read_text()
    I.status(a, "screening", "submitted")
    assert P.IDEAS.read_text().startswith(before)  # only appended
    assert I.nodes()[a]["status"] == "screening"


def test_rules(labdata):  # noqa: F811
    with pytest.raises(SystemExit):
        I.new("x", "h", ["no-such-family"])
    with pytest.raises(SystemExit):
        I.new("x", "  ", ["multi-fidelity"])
    with pytest.raises(SystemExit):
        I.new("x", "h", ["multi-fidelity"], parents=["i999"])
    i = I.new("x", "h", ["multi-fidelity"])
    with pytest.raises(SystemExit):
        I.close(i, "confirmed", "screen looked good")  # needs a read confirm
    with pytest.raises(SystemExit):
        I.close(i, "rejected", "")
    I.close(i, "rejected", "within noise on the screen")
    assert I.nodes()[i]["status"] == "rejected"


def test_family_extension(labdata):  # noqa: F811
    T.add("bandit-allocation", "allocate evaluations by UCB over donors", "UCB, Thompson sampling")
    assert "bandit-allocation" in T.known()
    I.new("ucb donors", "h", ["bandit-allocation"])
    with pytest.raises(SystemExit):
        T.add("bandit-allocation", "dup")


def test_code_identity_of_tracked_file():
    rec = I.code_identity(P.ROOT / "lab/agentkit/paths.py")
    assert rec["tracked"] in (True, False) and len(rec["sha256"]) == 64 and rec["path"] == "lab/agentkit/paths.py"

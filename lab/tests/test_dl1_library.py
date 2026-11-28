"""DL1: lib-v5 contains no Round 4 topology (nor a quarter turn of one) and keeps lib-v4 as its unchanged prefix."""
import json
import sys
from pathlib import Path

import pytest

F2 = Path(__file__).resolve().parents[2] / ".journal/day-review-20261011/fused2"
LIB5, LIB4 = F2 / "data/assets/lib-v5.json", F2 / "data/assets/lib-v4.json"
MANIFEST = F2 / "data/dl1-20261128/lib-v5-manifest.json"
pytestmark = pytest.mark.skipif(not LIB5.exists(), reason="lib-v5 not built")


def r4_orbits():
    """Round 4 topology strings come from the manifest-independent R4 runs' recorded targets (no engine needed)."""
    sys.path.insert(0, str(F2))
    from symmetry import turn_topology

    seeds = {int(l.split()[1]) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()}
    topos = set()
    for p in (F2 / "data/hx1-20261126/raw").glob("r4-leo-b*/r4-c*-rep2-long.json"):
        r = json.loads(p.read_text())
        if int(r["topology_seed"]) in seeds:
            topos.add(r["target"])
    assert len(topos) == 10
    out = set()
    for t in topos:
        cur = t
        for _ in range(4):
            out.add(cur)
            cur = turn_topology(cur)
    return seeds, out


def test_lib_v5_has_no_round4_topology():
    seeds, orbits = r4_orbits()
    entries = json.loads(LIB5.read_text())["entries"]
    assert not [e for e in entries if e["topology"] in orbits]
    assert not [e for e in entries if int(e.get("topology_seed", -1)) in seeds]


def test_lib_v5_extends_lib_v4_unchanged():
    v4 = json.loads(LIB4.read_text())["entries"]
    v5 = json.loads(LIB5.read_text())["entries"]
    assert len(v5) > len(v4)
    assert v5[: len(v4)] == v4
    assert all(e["loss"] <= 0.0 and e["lock_prior"] == 0.1986 and e["source"] for e in v5[len(v4):])


def test_manifest_matches_file():
    import hashlib

    m = json.loads(MANIFEST.read_text())
    assert m["sha256"] == hashlib.sha256(LIB5.read_bytes()).hexdigest()
    assert m["total_entries"] == len(json.loads(LIB5.read_text())["entries"])

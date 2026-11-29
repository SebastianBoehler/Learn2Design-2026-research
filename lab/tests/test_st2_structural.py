"""ST2 structural transplant (lab/st2/structural.py): identity round trip, type safety, alignment invariants."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
F2 = ROOT / ".journal/day-review-20261011/fused2"
sys.path.insert(0, str(F2))
sys.path.insert(0, str(ROOT / "lab/st2"))
B = pytest.importorskip("s2ft_base")
import structural as S  # noqa: E402

LIB = json.loads((F2 / "assets/lib-v5.json").read_text())["entries"]
WIDE = 1e12


def case(i):
    e = LIB[i]
    keys = list(e["kv"])
    return e, keys, np.full(len(keys), -WIDE), np.full(len(keys), WIDE)


def pairs(n=40, seed=3):
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < n:
        a, b = (int(v) for v in rng.choice(len(LIB), 2, replace=False))
        if LIB[b]["topology"] not in B.own_orbit(LIB[a]["topology"]):
            out.append((a, b))
    return out


@pytest.mark.parametrize("strict", [True, False])
def test_identical_topology_equals_positional(strict):
    for i in (0, 7, 400, 1200):
        e, keys, lb, ub = case(i)
        pi, score, ident = S.align(e["topology"], e["topology"])
        assert all(u == v for u, v in pi.items()) and score == ident
        x, info = S.structural(e["kv"], e["topology"], keys, e["topology"], lb, ub, strict=strict)
        np.testing.assert_array_equal(x, B.transplant(e["kv"], keys, lb, ub))
        assert info["moved"] == 0 and info["mapped"] == len(keys)


def test_same_topology_other_donor_equals_positional():
    by = {}
    for i, e in enumerate(LIB):
        by.setdefault(e["topology"], []).append(i)
    a, b = next(v[:2] for v in by.values() if len(v) >= 2)
    t, keys, lb, ub = case(a)
    d = LIB[b]
    x, _ = S.structural(d["kv"], d["topology"], keys, t["topology"], lb, ub)
    np.testing.assert_array_equal(x, B.transplant(d["kv"], keys, lb, ub))


def test_strict_never_copies_another_types_value():
    for a, b in pairs():
        t, keys, lb, ub = case(a)
        d = LIB[b]
        _, info = S.structural(d["kv"], d["topology"], keys, t["topology"], lb, ub, strict=True)
        for k, sk in zip(keys, info["src_keys"]):
            if sk is not None:
                assert S.unit_role(sk, d["topology"]) == S.unit_role(k, t["topology"]) is not None, (k, sk)


def test_mapped_values_come_from_the_named_donor_key():
    for a, b in pairs(10, seed=5):
        t, keys, lb, ub = case(a)
        d = LIB[b]
        x, info = S.structural(d["kv"], d["topology"], keys, t["topology"], lb, ub)
        for xi, sk in zip(x, info["src_keys"]):
            if sk is not None:
                assert xi == d["kv"][sk]


def test_alignment_is_a_typed_bijection_and_never_worse_than_identity():
    for a, b in pairs(30, seed=7):
        pi, score, ident = S.align(LIB[a]["topology"], LIB[b]["topology"])
        assert sorted(pi) == sorted(S.UNITS) and sorted(pi.values()) == sorted(S.UNITS)
        assert all((u in S.CELLS) == (v in S.CELLS) for u, v in pi.items())
        assert score >= ident
        assert S.align(LIB[a]["topology"], LIB[b]["topology"]) == (pi, score, ident)  # deterministic


def test_translated_block_is_found_with_its_edges():
    # donor = target with its cell rows cycled down by one: the two unchanged rows must map as a block
    t = "ABCDEFGHA-LSSLSSSSDSSL"
    d = "GHA" + "ABC" + "DEF" + "-" + t.split("-")[1]
    pi, score, _ = S.align(t, d)
    assert [pi[c] for c in ("11", "12", "13", "21", "22", "23")] == ["21", "22", "23", "31", "32", "33"]


def test_lock_fills_are_written_at_the_bound():
    lb, ub = np.array([-360.0]), np.array([360.0])
    v = S._resonant([350.0, -10.0, 359.0], lb[0], ub[0])
    assert v == pytest.approx(360.0 * (1 - 2 * S.TUNING_SAT))
    assert S._resonant([-350.0, -359.0, 5.0], lb[0], ub[0]) == pytest.approx(-360.0 * (1 - 2 * S.TUNING_SAT))


def test_map_key_substitutes_every_coordinate():
    pi = {"11": "22", "12": "23", "01": "14"}
    assert S.map_key("'mr11_ml12'|'length'", pi) == "'mr22_ml23'|'length'"
    assert S.map_key("'m01_mt11'|'length'", pi) == "'m14_mt22'|'length'"
    assert S.map_key("'boundary01'|'power'", pi) == "'boundary14'|'power'"
    assert S.map_key("'center11sus'|'mass'", pi) == "'center22sus'|'mass'"


def _load(name):
    import importlib.util
    spec = importlib.util.spec_from_file_location(f"st2_{name}", ROOT / f"lab/st2/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_check_targets_exclude_round4_and_fresh_set_4():
    C = _load("campaign")
    cs = C.cases()
    assert len(cs) == 30 and len({t for _, t in cs}) == 30
    r4 = {int(l.split()[1]) for l in (F2 / "r4cases.txt").read_text().splitlines() if l.strip()}
    f4 = {int(c["topology_seed"]) for c in json.loads((F2 / "data/hx4-20261128/fresh4-cases.json").read_text())["cases"]}
    assert not ({t for _, t in cs} & (r4 | f4))


def test_readout_per_arm_on_synthetic_sweep():
    R = _load("readout")
    don = [dict(topology=LIB[i]["topology"]) for i in range(10)]
    arm = dict(curve={"300": [5.0, -0.2, 1001.0] + [0.1] * 7}, deep_rows=list(range(10)),
               deep_curve={"1500": [-0.1 * i for i in range(10)]},
               power_deep=dict(rows=[], mw=[[2.0, 0.5], [2.0, 0.1]] + [[0.0, 3.0]] * 8))
    r = dict(donors=don, arms={"positional": arm})
    p = R.per_arm(r, "positional")
    assert p["best1500"] == pytest.approx(-0.9) and p["kth1500"] == pytest.approx(-0.2)
    assert p["feas300"] == 9 and p["neg300"] == 1 and p["routes"] == 2

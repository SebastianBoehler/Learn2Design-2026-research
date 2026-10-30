"""CPU tests for cells.py grid units and type-matched mapping (run: pytest -q test_cells.py)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cells  # noqa: E402

KEYS = ["'ml11'|'reflectivity'", "'ml11sus'|'mass'", "'center11'|'tuning'", "['mr11_ml12', 'length']",
        "'ml12'|'reflectivity'", "'m01'|'reflectivity'", "'m01_mt11'|'length'", "'boundary01'|'power'"]


def test_units_and_blocks():
    assert cells.units_of("['mr11_ml12', 'length']") == {('cell', '11'), ('cell', '12')}
    assert cells.units_of("'m01_mt11'|'length'") == {('port', '01'), ('cell', '11')}
    b, own = cells.blocks(KEYS), cells.own_keys(KEYS)
    assert b[('cell', '11')] == [0, 1, 2, 3, 6] and own[('cell', '11')] == [0, 1, 2]
    assert own[('port', '01')] == [5, 7] and own[('cell', '12')] == [4]


def test_substitute_only_the_unit_coordinate():
    assert cells.substitute("['mr11_ml12', 'length']", '11', '22') == "['mr22_ml12', 'length']"
    assert cells.substitute("'boundary24bhbs'|'angle'", '24', '01') == "'boundary01bhbs'|'angle'"


def test_type_matched_copies_nearest_same_type_unit():
    keys = ["'ml11'|'reflectivity'", "'ml12'|'reflectivity'", "'ml13'|'reflectivity'"]
    lb, ub = np.zeros(3), np.ones(3)
    target = 'ABA' + 'CCCCCC-' + 'L' * 12  # cells 11 A, 12 B, 13 A
    donor = 'BAB' + 'CCCCCC-' + 'L' * 12   # cells 11 B, 12 A, 13 B
    kv = {"'ml11'|'reflectivity'": 0.1, "'ml12'|'reflectivity'": 0.2, "'ml13'|'reflectivity'": 0.3}
    x, mapped = cells.type_matched(np.array([0.1, 0.2, 0.3]), keys, target, kv, donor, lb, ub)
    assert mapped == 3 and np.allclose(x, [0.2, 0.1, 0.2])  # A <- donor 12, B <- donor 11 (nearest, then lower coord)

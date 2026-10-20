"""Sub-block embedding of size-3 S2fTX donors into a size-4 UIFO grid (lab/transfer/size4)."""
from lab.transfer.size4 import embed_library as E

DONOR = {
    "'mt11'|'reflectivity'": 0.5, "'center22sus'|'mass'": 3.0, "'m01_mt11'|'length'": 7.0,
    "'boundary01'|'power'": 10.0, "'boundary14'|'db'": 2.0, "'boundary43'|'power'": 20.0,
    "'boundary03bhbs'|'tuning'": 9.0,
    "['mr11_ml12', 'length']|['mr21_ml22', 'length']": 4.0,
}


def test_orders_match_differometor_sorting():
    assert E.boundary_order(3) == ["01", "02", "03", "10", "14", "20", "24", "30", "34", "41", "42", "43"]
    assert len(E.boundary_order(4)) == 16 and E.boundary_order(4)[-1] == "54"
    assert E.interior_order(4)[:5] == ["11", "12", "13", "14", "21"]


def test_offset_00_keeps_top_left_edges_and_drops_inner_ports():
    kv = E.shift_kv(DONOR, 0, 0, 4)
    assert kv["'mt11'|'reflectivity'"] == 0.5 and kv["'boundary01'|'power'"] == 10.0
    assert "'boundary14'|'db'" not in kv and "'boundary43'|'power'" not in kv  # now interior cells
    assert kv["['mr11_ml12', 'length']|['mr21_ml22', 'length']"] == 4.0
    assert kv["'mr11_ml12'|'length'"] == 4.0


def test_offset_11_moves_far_edges_onto_target_rim():
    kv = E.shift_kv(DONOR, 1, 1, 4)
    assert kv["'mt22'|'reflectivity'"] == 0.5 and kv["'center33sus'|'mass'"] == 3.0
    assert kv["'boundary25'|'db'"] == 2.0 and kv["'boundary54'|'power'"] == 20.0
    assert "'boundary12'|'power'" not in kv and "'m12_mt22'|'length'" not in kv  # top port became a cell
    assert kv["'mr22_ml23'|'length'"] == 4.0  # tie pattern differs: parts survive


def test_shift_topology_places_cells_and_ports():
    topo = "ABCDEFGHA-" + "LSSLSSSSDSSL"
    t00 = E.shift_topology(topo, 0, 0, 4)
    inner, ports = t00.split("-")
    assert inner == "ABC?DEF?GHA?????" and len(ports) == 16
    port = dict(zip(E.boundary_order(4), ports))
    assert port["01"] == "L" and port["10"] == "L" and port["15"] == "?" and port["54"] == "?"
    port11 = dict(zip(E.boundary_order(4), E.shift_topology(topo, 1, 1, 4).split("-")[1]))
    assert port11["54"] == "L" and port11["01"] == "?"


def test_embed_entries_multiplies_by_offsets():
    entries = [dict(topology="ABCDEFGHA-LSSLSSSSDSSL", kv=DONOR, loss=-0.3)]
    out = E.embed_entries(entries, 4, [(0, 0), (0, 1), (1, 0), (1, 1)])
    assert len(out) == 4 and out[3]["embed"]["offset"] == [1, 1] and out[0]["loss"] == -0.3

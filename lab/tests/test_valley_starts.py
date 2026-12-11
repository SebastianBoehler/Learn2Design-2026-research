import json

import numpy as np

from lab.valley.starts import load_pool, pair_key, placement, placements, reflect_topology, transfer


def test_d4_orbit_placement_and_numbered_transfer(tmp_path):
    donor = "AFCEDGEHB-LSDHSLDHDHLS"
    orbit = {row[0] for row in placements(donor)}
    assert len(orbit) == 8
    for transformed in orbit:
        assert {row[0] for row in placements(transformed)} == orbit
        assert placement(transformed, donor, reflections=True)[0] == transformed
    target = reflect_topology(donor)
    assert reflect_topology(target) == donor
    _, mirrored, turns = placement(target, donor, reflections=True)
    assert mirrored and turns == 0

    donor_pairs = [("ml12", "tuning"), ("mt22", "tuning"), ("boundary01", "power"),
                   [["ml11_ml12", "length"], ["m01_mt11", "length"], ["m02_mt12", "length"]]]
    kv = dict(zip(map(pair_key, donor_pairs), [25, 55, 80, 19], strict=True))
    target_pairs = [("mr12", "tuning"), ("m11", "tuning"), ("boundary03", "power"),
                    [["mt13_m03", "length"], ["m02_mt12", "length"]]]
    np.testing.assert_array_equal(transfer(kv, target_pairs, [[0] * 4, [100] * 4], mirrored, turns),
                                  [25, 40, 80, 19])

    path = tmp_path / "donors.json"
    path.write_text(json.dumps({"entries": [
        {"topology": donor, "loss": -.9, "kv": kv},
        {"topology": target, "loss": -1., "kv": kv},
        {"topology": "AAAAAAAAA-LSDHSLDHDHLS", "loss": -.8, "kv": kv}
    ]}))
    pool, record = load_pool(path, 2)
    assert [row["loss"] for row in pool] == [-1., -.8]
    assert record["entries"] == 3 and record["pool_size"] == 2

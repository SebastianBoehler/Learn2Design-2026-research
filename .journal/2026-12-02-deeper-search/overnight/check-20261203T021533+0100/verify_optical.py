"""Recompute the optical decisions from the retained vectors and spectra."""

import json
from pathlib import Path

import numpy as np

from optical_probe import DIRECTIONS, read


HERE = Path(__file__).resolve().parent


def verify(block, step):
    rows = block["rows"]
    assert set(rows) == {"center", "common+1", "common-1", "differential+1", "differential-1"}
    for row in rows.values():
        assert row["feasible"] == (max(row["utilization"].values()) <= 1)
    response = {name: np.asarray(row["transfer_real"]) + 1j * np.asarray(row["transfer_imag"])
                for name, row in rows.items()}
    center = rows["center"]
    scaled = np.linalg.norm(response["center"]) * (2 * step)
    slopes = np.stack([(response[f"{mode}+1"] - response[f"{mode}-1"]) / scaled
                       for mode in DIRECTIONS], axis=1)
    singular = np.linalg.svd(np.vstack([slopes.real, slopes.imag]), compute_uv=False)
    np.testing.assert_allclose(singular, block["response_singular_values_per_degree"], rtol=1e-12)
    winner = min((name for name, row in rows.items() if row["feasible"]), key=lambda name: rows[name]["loss"])
    return dict(feasible_neighbors=sorted(name for name, row in rows.items() if name != "center" and row["feasible"]),
                limiting_group=max(center["utilization"], key=center["utilization"].get),
                max_center_cap_ratio=max(center["utilization"].values()), best_move=winner,
                loss_delta=rows[winner]["loss"] - center["loss"], condition=float(singular[0] / singular[1]))


def verify_case(case):
    full, digest = read(HERE / f"optical-{case}.json")
    reduced, half = full["blocks"]["0.99"], read(HERE / f"half-{case}.json")[0]
    nominal = full["blocks"]["1.00"]
    assert half["prior_sha256"] == digest
    assert half["input_sha256"] == full["input_sha256"]
    assert nominal["rows"]["center"] == half["block"]["rows"]["center"]
    summaries = [verify(nominal, full["step_degrees"]), verify(reduced, full["step_degrees"]),
                 verify(half["block"], half["step_degrees"])]
    base, lower, smaller = summaries
    assert set(lower["feasible_neighbors"]) == set(base["feasible_neighbors"])
    np.testing.assert_allclose([base["condition"], smaller["condition"]],
                               [half["condition_full"], half["condition_half"]], rtol=1e-12)
    assert half["persistent_above_20"] == (min(base["condition"], smaller["condition"]) > 20)
    return dict(case=case, nominal=base, reduced=lower, half=smaller,
                calls=full["stock_calls"] + half["stock_calls"],
                seconds=full["seconds"] + half["seconds"])


if __name__ == "__main__":
    print(json.dumps([verify_case(case) for case in ("c2", "c8", "c9")], indent=2))

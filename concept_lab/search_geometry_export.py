"""Measured EXP078 slices and the retained first EXP122 refinement update."""

import json
import math
import numpy as np

from concept_lab.search_export import checked, digest, projection
from lab.gentle_refinement.numerical_review import checked as checked_arrays, update

SLICE_HASHES = {
    173: "a9b2f1549aa22bf684fa081d0750cb05d98ef7e11115203cc209c4a9dd4e6f4a",
    174: "c34b0ce056b69ff5486585bffbb6edab4152779404b25d64145432d6c7bf8a1e",
    175: "e6384d9aa563ea6a7a642f2602181b7e399f350f75ca0d12c4e444a4ca0e8a64",
    176: "28932be9b6118acb998302882f89ed751b6e0b349a585ddbbb6db4f2e18f1b7f",
    177: "5be2146e02f0eec998a7c0c5cb0cb53e98c6bac996a5e69aecebc5103374c641",
}
RECEIPT = "run_data/exp122/observation-20260916-223452.json"
RECEIPT_HASH = "3a2d76edff750b1ce2c00327b68352d12a6b3163b6184aaa408f9d2dab7fa1d7"


def slices(root):
    result = []
    expected = {(i / 4, j / 4) for i in range(5) for j in range(5 - i)}
    for seed, sha in SLICE_HASHES.items():
        relative = f"run_data/exp078_action_landscape/results/topology{seed}/optimizer65101/landscape.json"
        row = json.loads(checked(root, relative, sha).read_text())
        points = row["observations"]
        coords = {(p["alpha_archive"], p["beta_rescue"]) for p in points}
        if (
            row["status"] != "success"
            or row["eval_count"] != 15
            or len(points) != 15
            or coords != expected
            or row["preclock_eval_count"] != 0
            or any(not math.isfinite(p["loss"]) for p in points)
        ):
            raise ValueError("invalid measured simplex")
        result.append(
            dict(
                topology=seed,
                points=points,
                raw=relative,
                sha256=sha,
                base_hash=row["base_hash"],
                source=row["campaign_source_fingerprint"],
            )
        )
    return result


def paths(root):
    receipt = json.loads(checked(root, RECEIPT, RECEIPT_HASH).read_text())
    result, vectors = [], []
    for block in (2, 3):
        for lane in ("a", "b"):
            key = f"blocks/{block}/{lane}"
            row = receipt["data"][key + "/validated.json"]["data"]
            records = row["gradient_prefix"]
            if len(records) != 2 or [r["call"] for r in records] != [1, 2]:
                raise ValueError("expected consecutive prefix calls")
            arrays = []
            raw = []
            for record in records:
                relative = f"run_data/exp122/gradient-review/{key}/{record['file']}"
                arrays.append(checked_arrays(root / relative, record))
                raw.append(dict(path=relative, sha256=record["sha256"]))
            first, second = arrays
            if (
                first["candidates"].shape != (64, 185)
                or second["candidates"].shape != first["candidates"].shape
                or not np.allclose(
                    second["candidates"] - first["candidates"], update(first["gradients"]), atol=1e-12, rtol=1e-10
                )
            ):
                raise ValueError("retained states do not match the first Adam update")
            if records[1]["seconds"] <= records[0]["seconds"]:
                raise ValueError("invalid prefix timing")
            frames = [
                dict(seconds=r["seconds"], losses=a["losses"].tolist(), feasible=a["feasible"].tolist())
                for r, a in zip(records, arrays, strict=True)
            ]
            result.append(
                dict(
                    id=f"{block}-{lane}",
                    method=row["assignment"]["method"],
                    topology=row["assignment"]["topology_seed"],
                    identity=row["identity"],
                    source=row["source"],
                    frames=frames,
                    raw=raw,
                )
            )
            vectors.append([a["candidates"] for a in arrays])
    if len({r["identity"]["base_hash"] for r in result}) != 1:
        raise ValueError("path bases differ")
    center, basis, variance = projection(np.concatenate([v[0] for v in vectors]))
    for run, pair in zip(result, vectors, strict=True):
        for frame, candidates in zip(run["frames"], pair, strict=True):
            frame["xy"] = ((candidates - center) @ basis.T).tolist()
    return dict(
        runs=result,
        center=center.tolist(),
        basis=basis.tolist(),
        variance=variance,
        receipt=RECEIPT,
        receipt_sha256=digest(root / RECEIPT),
    )


def geometry(root):
    return dict(slices=slices(root), paths=paths(root))

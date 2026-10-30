"""Local-only EXP118 explorer export from hash-bound completed evidence."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path

import numpy as np

RECEIPT = "run_data/exp118/per-file-closure-20260919/consolidated-validation.json"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def checked(root, relative, expected):
    path = (root / relative).resolve()
    if not path.is_relative_to(root.resolve()) or digest(path) != expected:
        raise ValueError(f"evidence identity mismatch: {relative}")
    return path


def progress(trace, budget, retain_seconds=0):
    """Keep every incumbent change; thin only current-batch observations."""
    curve, best, previous, sampled, count = [], None, -1.0, -math.inf, 0
    for event in trace:
        seconds = float(event["seconds"])
        if not math.isfinite(seconds) or seconds < previous or seconds < 0:
            raise ValueError("nonmonotonic trace clock")
        previous = seconds
        pairs = list(zip(event["losses"], event["feasible"], strict=True))
        if seconds > budget:
            continue
        count += len(pairs)
        valid = [v for v, f in pairs if f and v is not None and math.isfinite(v)]
        current = min(valid) if valid else None
        improved = current is not None and (best is None or current < best)
        if improved:
            best = current
        row = dict(seconds=seconds, current=current, best=best, evaluations=count)
        if improved or seconds <= retain_seconds or seconds - sampled >= 30:
            curve.append(row)
            sampled = seconds
        last = row
    if not count:
        raise ValueError("no in-budget observations")
    if curve[-1] != last:
        curve.append(last)
    return curve


def screen_points(row, arrays):
    """Bind screen vectors to the exact prefix, without guessing chain IDs."""
    n = len(arrays["candidates"])
    observed, flags, times = [], [], []
    for event in row["trace"]:
        if len(observed) >= n:
            break
        observed.extend(event["losses"])
        flags.extend(event["feasible"])
        times.extend([event["seconds"]] * len(event["losses"]))
    losses = np.array([np.nan if v is None else v for v in observed])
    if (
        len(observed) != n
        or not np.array_equal(losses, arrays["losses"], equal_nan=True)
        or not np.array_equal(flags, arrays["feasible"])
    ):
        raise ValueError("screen does not match recorded evaluation prefix")
    return [
        dict(index=i, seconds=float(times[i]), loss=float(v) if math.isfinite(v) else None, feasible=bool(flags[i]))
        for i, v in enumerate(arrays["losses"])
    ]


def projection(vectors):
    if vectors.ndim != 2 or not np.isfinite(vectors).all():
        raise ValueError("invalid projection vectors")
    center = vectors.mean(axis=0)
    _, singular, basis = np.linalg.svd(vectors - center, full_matrices=False)
    basis = basis[:2]
    for axis in basis:
        if axis[np.argmax(np.abs(axis))] < 0:
            axis *= -1
    energy = np.sum(singular**2)
    variance = (singular[:2] ** 2 / energy).tolist() if energy else [0.0, 0.0]
    return center, basis, variance


def build(root):
    receipt_path = root / RECEIPT
    receipt = json.loads(receipt_path.read_text())
    runs, clouds = [], {}
    for relative, sha in sorted(receipt["files"].items()):
        if not relative.endswith("/result.json"):
            continue
        path = checked(root, relative, sha)
        row = json.loads(path.read_text())
        topology = row["identity"]["topology_seed"]
        if topology not in (397, 398, 399):
            continue
        if row["status"] != "success" or not row["validation"]["full_budget"]:
            raise ValueError("expected complete four-hour evidence")
        if row["source"] != receipt["source"]:
            raise ValueError("source differs from closure receipt")
        records = row["screen_audit"]["screens"]
        if len(records) != 1:
            raise ValueError("expected one initial screen")
        record = records[0]
        array_path = path.parent / record["file"]
        array_relative = str(array_path.relative_to(root))
        checked(root, array_relative, record["sha256"])
        if receipt["files"][array_relative] != record["sha256"]:
            raise ValueError("array differs from closure receipt")
        with np.load(array_path, allow_pickle=False) as saved:
            arrays = {k: saved[k] for k in ("candidates", "losses", "feasible")}
        points = screen_points(row, arrays)
        curve = progress(row["trace"], row["nominal_seconds"], points[-1]["seconds"])
        endpoint = row["validation"]["checkpoints"]["14400"]
        if curve[-1]["best"] != endpoint:
            raise ValueError("reconstructed endpoint differs from validation")
        run = dict(
            id=f"{topology}-{row['method']}",
            topology=topology,
            method=row["method"],
            status=row["status"],
            source=row["source"],
            identity=row["identity"],
            budget=row["nominal_seconds"],
            scored_at=row["scoring_started_at"],
            curve=curve,
            points=points,
            dimensions=arrays["candidates"].shape[1],
            raw=relative,
            sha256=sha,
            arrays=array_relative,
            arrays_sha256=record["sha256"],
            trajectory_available=False,
        )
        runs.append(run)
        clouds[run["id"]] = arrays["candidates"]
    if len(runs) != 6:
        raise ValueError("expected six complete EXP118 arms")
    projections = {}
    for topology in sorted({r["topology"] for r in runs}):
        group = [r for r in runs if r["topology"] == topology]
        if len({r["identity"]["base_hash"] for r in group}) != 1:
            raise ValueError("cannot share coordinates across different bases")
        vectors = np.concatenate([clouds[r["id"]] for r in group])
        center, basis, variance = projection(vectors)
        projections[str(topology)] = dict(
            center=center.tolist(), basis=basis.tolist(), variance=variance, dimensions=len(center)
        )
        for run in group:
            xy = (clouds[run["id"]] - center) @ basis.T
            for point, coords in zip(run["points"], xy, strict=True):
                point["xy"] = coords.tolist()
    return dict(
        schema_version=1,
        experiment="EXP118",
        exported_at=datetime.now(timezone.utc).isoformat(),
        observed_at=receipt["observed_at"],
        receipt=RECEIPT,
        receipt_sha256=digest(receipt_path),
        runs=runs,
        projections=projections,
    )


def main():
    from concept_lab.search_geometry_export import geometry

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    bundle = build(root)
    bundle.update(geometry(root))
    output = root / "run_data/search-explorer/data.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    temporary = output.with_suffix(".tmp")
    temporary.write_text(json.dumps(bundle, allow_nan=False, separators=(",", ":")) + "\n")
    temporary.replace(output)
    print(f"{output}: {len(bundle['runs'])} hash-verified runs")


if __name__ == "__main__":
    main()

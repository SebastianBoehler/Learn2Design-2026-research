"""Export an actual recorder stream with a fixed projection and exact parent edges."""

import argparse
from datetime import datetime, timezone
import hashlib
from pathlib import Path

import numpy as np

from concept_lab.search_export import projection
from lab.campaigns.durable_json import write_json_durable
from lab.telemetry.replay import read_trajectory


def build(path, root):
    blob = path.read_bytes()
    replay = read_trajectory(blob)
    frames = replay["frames"]
    if not frames or len(frames[0]["vectors"]) < 2:
        raise ValueError("need at least two evaluated candidates to project")
    center, basis, variance = projection(np.asarray(frames[0]["vectors"]))
    points, edges, previous, lookup = [], [], {}, {}
    for frame in frames:
        xy = (np.asarray(frame["vectors"]) - center) @ basis.T
        for slot, candidate in enumerate(frame["candidate_ids"]):
            loss = frame["losses"][slot]
            if loss is None:
                previous.pop(candidate, None)
                continue
            index = len(points)
            points.append(
                dict(
                    xy=xy[slot].tolist(),
                    loss=loss,
                    feasible=frame["feasible"][slot],
                    candidate=candidate,
                    seconds=frame["seconds"],
                    frame=frame["frame"],
                    evaluation=frame["evaluation_ids"][slot],
                    slot=slot,
                )
            )
            lookup[(frame["frame"], slot)] = index
            if candidate in previous:
                edges.append([previous[candidate], index, "path"])
            previous[candidate] = index
    first = {}
    for i, point in enumerate(points):
        first.setdefault(point["candidate"], i)
    for event in replay["events"]:
        if event["kind"] != "replacement" or event["parent"] is None:
            continue
        parent = event["parent"]
        source = lookup.get((parent["frame"], parent["slot"]))
        target = first.get(event["candidate_id"])
        if source is not None and target is not None:
            edges.append([source, target, "branch"])
    return dict(
        schema_version=1,
        exported_at=datetime.now(timezone.utc).isoformat(),
        raw=str(path.resolve().relative_to(root.resolve())),
        raw_sha256=hashlib.sha256(blob).hexdigest(),
        identity=replay["identity"],
        terminal=replay["terminal"],
        gaps=replay["gaps"],
        frame_count=len(frames),
        points=points,
        edges=edges,
        events=replay["events"],
        projection=dict(
            center=center.tolist(),
            basis=basis.tolist(),
            variance=variance,
            fit="first evaluated population only; fixed for the whole replay",
        ),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("trajectory", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    output = root / "run_data/search-explorer/trajectory.json"
    write_json_durable(output, build(args.trajectory, root))
    print(output)

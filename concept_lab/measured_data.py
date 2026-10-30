"""Export local hash-verified experiment artifacts, without Objective evaluations."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
from .measured_geometry import project_snapshots, topology_graph

EXP091 = "exp091-adaptive-20260906-111552-d07888d0"
EXP092 = ("exp092-top377-20260906-133831-52cb000f", "exp092-top378-20260906-133902-52cb000f")


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified(root, relative, hashes):
    path = root / relative
    if digest(path) != hashes[relative]:
        raise ValueError("evidence hash mismatch: " + str(path))
    return read(path)


def curve(phase, inherited=None, cutoff=None):
    best = inherited
    points, count, previous = [], 0, -1.0
    for event in phase["trace"]:
        seconds = event["seconds"]
        if not math.isfinite(seconds) or seconds < previous:
            raise ValueError("invalid event clock")
        previous = seconds
        losses, feasible = event["losses"], event["feasible"]
        if not losses or len(losses) != len(feasible):
            raise ValueError("batch shape mismatch")
        count += len(losses)
        valid = [
            loss for loss, ok in zip(losses, feasible, strict=True) if ok and loss is not None and math.isfinite(loss)
        ]
        batch = min(valid) if valid else None
        if batch is not None and (cutoff is None or seconds <= cutoff):
            best = batch if best is None else min(best, batch)
        points.append(dict(seconds=seconds, current=batch, archive=best, evaluations=count))
    if count != phase["eval_count"]:
        raise ValueError("evaluation count mismatch")
    if "best" in phase and best != phase["best"]["loss"]:
        raise ValueError("archive mismatch")
    # Keep every archive improvement and ~400 regular current-batch observations.
    keep = set(range(0, len(points), max(1, len(points) // 400)))
    if points:
        keep.add(len(points) - 1)
    for i, point in enumerate(points):
        if i == 0 or point["archive"] != points[i - 1]["archive"]:
            keep.add(i)
    return [points[i] for i in sorted(keep)]


def build(canonical, topology_path, output):
    output.mkdir(parents=True, exist_ok=True)
    sources = output / "measured-sources"
    sources.mkdir(exist_ok=True)
    provenance = []

    def retain(root, name, hashes, label):
        value = verified(root, name, hashes)
        target = sources / (label + ".json")
        target.write_bytes((root / name).read_bytes())
        provenance.append(
            dict(
                label=label,
                path="data/measured-sources/" + target.name,
                sha256=hashes[name],
                original=str((root / name).relative_to(canonical)),
            )
        )
        return value

    root = canonical / "run_data/exp091" / EXP091
    hashes = read(root / "terminal-file-hashes.json")
    deployment = read(root / "deployment.json")
    if digest(root / "source.tar.gz") != deployment["archive_sha256"]:
        raise ValueError("frozen source archive mismatch")
    row = retain(root, "science/raw/376-result.json", hashes, "exp091-376-result")
    if row["source"] != deployment["source"] or row["status"] != "success":
        raise ValueError("EXP091 source or outcome mismatch")
    topology = read(topology_path)
    base_hash = hashlib.sha256(json.dumps(topology["base"], sort_keys=True, default=str).encode()).hexdigest()
    if base_hash != row["identity"]["base_hash"] or topology["objective_evaluations"] != 0:
        raise ValueError("topology reconstruction identity mismatch")
    (sources / "topology376.json").write_bytes(topology_path.read_bytes())
    provenance.append(
        dict(
            label="topology376",
            path="data/measured-sources/topology376.json",
            sha256=digest(topology_path),
            original="zero-evaluation local reconstruction",
        )
    )
    phases = row["phases"]
    replay = dict(
        experiment="EXP091",
        topology=376,
        source=row["source"],
        base_hash=base_hash,
        source_archive_sha256=deployment["archive_sha256"],
        topology_graph=topology_graph(topology["base"]),
        projection=project_snapshots(phases),
        phases={},
    )
    for name, phase in phases.items():
        inherited = None if name == "prefix" else phases["prefix"]["best"]["loss"]
        replay["phases"][name] = dict(
            curve=curve(phase, inherited),
            resets=phase["resets"],
            best=phase["best"]["loss"],
            seconds=phase["scored_seconds"],
            evaluations=phase["eval_count"],
            inherited_archive=inherited,
            chains=len(phase["initial_params"]),
        )
    live = []
    for name in EXP092:
        root = canonical / "run_data/exp092" / name
        deployment = read(root / "deployment.json")
        if digest(root / "source.tar.gz") != deployment["archive_sha256"]:
            raise ValueError("EXP092 source archive mismatch")
        terminal = (root / "failure-file-hashes.json").exists()
        hashes = read(root / ("failure-file-hashes.json" if terminal else "monitor-file-hashes.json"))
        probe = verified(root, "science/runtime_probe.json", hashes)
        if probe["source"] != deployment["source"] or probe["objective_evaluations"] != 0:
            raise ValueError("EXP092 probe mismatch")
        observed = read(root / "monitor-observed.json") if not terminal else None
        lane = dict(
            topology=deployment["topology"],
            source=deployment["source"],
            state="failed" if terminal else observed["state"],
            observed_at=None if terminal else observed["observed_at"],
            methods=[],
        )
        for method in ("control", "rank14", "rank4"):
            result = f"science/raw/{method}-result.json"
            progress = f"science/raw/{method}-result.progress.json"
            relative = result if result in hashes else progress if progress in hashes else None
            if relative is None:
                lane["methods"].append(dict(method=method, status="no captured row", curve=[]))
                continue
            raw = retain(root, relative, hashes, f"exp092-{lane['topology']}-{method}")
            if raw["source"] != lane["source"] or raw["topology"] != lane["topology"] or raw["method"] != method:
                raise ValueError("EXP092 row identity mismatch")
            lane["methods"].append(
                dict(
                    method=method,
                    status=raw.get("status", "progress only"),
                    evaluations=raw["eval_count"],
                    seconds=raw.get("scored_seconds", raw.get("seconds")),
                    curve=curve(raw, cutoff=14400) if "trace" in raw else [],
                )
            )
        live.append(lane)
    bundle = dict(
        schema_version=1,
        exported_at=datetime.now(timezone.utc).isoformat(),
        replay=replay,
        live=live,
        provenance=provenance,
    )
    destination = output / "measured.json"
    temporary = destination.with_suffix(".tmp")
    temporary.write_text(json.dumps(bundle, allow_nan=False, separators=(",", ":")) + "\n")
    temporary.replace(destination)
    return bundle


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path, required=True)
    parser.add_argument("--topology", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("docs/explainer/concept-lab/data"))
    args = parser.parse_args()
    bundle = build(args.canonical, args.topology, args.output)
    print("Exported verified EXP091 snapshots and EXP092 captured progress:", args.output / "measured.json")

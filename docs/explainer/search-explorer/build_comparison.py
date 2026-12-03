"""Bundle the private AN1 comparison as a portable, offline HTML file."""
import argparse
import json
import math
import sqlite3
from pathlib import Path

import numpy as np

from lab.agentkit import paths
from lab.analysis import an1_core
from lab.atlas.ingest import design_key

HERE = Path(__file__).parent
SOURCE = paths.CAMPAIGN_DATA / "an1-20261201"


def project_samples(seed, anchors, rows):
    """Project saved samples using the same fixed endpoint PCA as the atlas."""
    top = an1_core.topology(seed)

    def coordinates(vectors):
        return (an1_core.physics_features(vectors, top["keys"], top["bounds"]),
                an1_core.unit_features(vectors, top["bounds"]))

    vectors = np.array([p["x"] for p in anchors])
    fits = np.array([r["kind"] in {"endpoint", "final"} for r in rows])
    transforms = []
    for field, features in zip(("physics", "unit"), coordinates(vectors), strict=True):
        fit = features[fits]
        center = fit.mean(0)
        _, _, vh = np.linalg.svd(fit - center, full_matrices=False)
        basis = vh[:2].T
        reference = np.array([r[field] for r in rows])
        projected = (features - center) @ basis
        basis = basis * np.where((projected * reference).sum(0) < 0, -1, 1)
        if not np.allclose((features - center) @ basis, reference, atol=1e-8):
            raise ValueError(f"saved PCA basis differs for topology {seed}")
        transforms.append((center, basis))

    samples = []
    for row in rows:
        if row["kind"] != "final":
            continue
        run = paths.RAW / row["run"]
        rec = run.with_name(f"{run.name}.rec")
        result = json.loads((run / "result.json").read_text())
        if result["topology_seed"] != seed or result["best"] != row["loss"]:
            raise ValueError(f"recorded run mismatch: {run}")
        with np.load(rec / "reservoir.npz", allow_pickle=False) as reservoir, np.load(
            rec / "evals.npz", allow_pickle=False
        ) as evaluations:
            idx = reservoir["idx"]
            x = reservoir["x"]
            if np.any(idx < 0) or np.any(idx >= len(evaluations["loss"])):
                raise ValueError(f"invalid reservoir evaluation index: {run}")
            loss, times, feasible = (evaluations[k][idx] for k in ("loss", "t", "feasible"))
            if not np.array_equal(loss, reservoir["loss"].astype(loss.dtype), equal_nan=True):
                raise ValueError(f"reservoir loss mismatch: {run}")
            if not np.array_equal(feasible, reservoir["feasible"]):
                raise ValueError(f"reservoir feasibility mismatch: {run}")
        xy = [(f - mean) @ basis for f, (mean, basis) in zip(coordinates(x), transforms, strict=True)]
        finite = np.isfinite(np.column_stack((loss, times, *xy))).all(1)
        packed = np.round(np.column_stack((times, loss, feasible, *xy))[finite], 6)
        samples.append({"run": row["run"], "arm": row["arm"],
                        "indices": idx[finite].tolist(), "values": packed.tolist(),
                        "omitted_nonfinite": int((~finite).sum())})
    return samples


def export():
    points = {}
    for line in (SOURCE / "points-r4.jsonl").read_text().splitlines():
        p = json.loads(line)
        if p["label"] in points:
            raise ValueError(f"duplicate AN1 point {p['label']}")
        points[p["label"]] = p
    if not points:
        raise ValueError("AN1 points archive is empty")

    spectra = {}
    db = (paths.DATA / "atlas/atlas.sqlite").resolve().as_uri() + "?mode=ro"
    with sqlite3.connect(db, uri=True) as con:
        for key, hz, loss in con.execute("select design, hz, lf from freq order by design, k"):
            series = spectra.setdefault(key, [])
            if not math.isfinite(hz) or hz <= 0 or not math.isfinite(loss) or (series and hz <= series[-1][0]):
                raise ValueError(f"invalid or unordered spectral row for {key}")
            series.append([hz, loss])

    data = {}
    for group in json.loads((SOURCE / "map.json").read_text()):
        case = group["case"]
        if case in data:
            raise ValueError(f"duplicate topology {case}")
        anchors = []
        for row in group["rows"]:
            p = points.pop(row["label"])
            anchors.append(p)
            if p["topology_seed"] != group["seed"] or p["loss"] != row["loss"]:
                raise ValueError(f"AN1 identity mismatch at {row['label']}")
            row["measured_t"] = p.get("t_rec", row["t"])
            row["spectrum"] = spectra.get(design_key(group["seed"], p["x"]))
            for projection in ("physics", "unit", "share"):
                if not all(math.isfinite(value) for value in row[projection]):
                    row[projection] = None
        data[case] = {"seed": group["seed"], "rows": group["rows"],
                      "samples": project_samples(group["seed"], anchors, group["rows"])}
    if points:
        raise ValueError(f"{len(points)} unmatched AN1 points")
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("run_data/search-explorer/compare.html"))
    args = parser.parse_args()
    data = export()
    out = (HERE / "comparison.html").read_text()
    out = out.replace("/* STYLE */", (HERE / "comparison.css").read_text())
    camera = (HERE / "camera.mjs").read_text().replace("export ", "")
    scripts = [camera, (HERE / "comparison-3d.js").read_text(), (HERE / "comparison.js").read_text()]
    out = out.replace("/* SCRIPT */", '"use strict";\n' + "\n".join(scripts))
    out = out.replace("/* DATA */", json.dumps(data, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c"))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(out)
    rows = [r for g in data.values() for r in g["rows"]]
    samples = sum(len(s["indices"]) for g in data.values() for s in g["samples"])
    print(f"{samples:,} archived evaluation samples")
    print(f"{args.out}: {len(data)} topologies, {len(rows)} points, {sum(bool(r['spectrum']) for r in rows)} spectra")


if __name__ == "__main__":
    main()

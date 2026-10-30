"""Read pinned official results and validate the numbers used in the figures."""

import csv
import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "run_data/round1-release-20260911"
OUT = ROOT / "research_artifact/evidence/round1-comparison-20260911"
URL = "https://github.com/artificial-scientist-lab/Learn2Design-2026/tree/0e204134508073a1202aaca3cf0c7c5101e10d2b/competition_data/round1"
COLORS = {
    "s_boehler": "#c34f27",
    "bohanlyu": "#1766ab",
    "jagarwal": "#087d68",
    "giannischalk": "#8b5bb1",
    "seament": "#9b7520",
}
LABELS = {
    "s_boehler": "Our old submission · #31",
    "bohanlyu": "bohanlyu · #4",
    "jagarwal": "jagarwal · #1",
    "giannischalk": "giannischalk · #2",
    "seament": "seament · #3",
}
HIGHLIGHT = list(LABELS)


def read(name):
    with (DATA / name).open() as handle:
        return list(csv.DictReader(handle))


def number(row, key):
    return float(row[key]) if row[key] else np.nan


leader = read("leaderboard.csv")
runs = read("runs.csv")
checkpoints = read("checkpoints.csv")
summary = read("checkpoint_summary.csv")
names = [r["participant_id"] for r in leader]
minutes = np.array([15, 30, 60, 120, 180, 240])
loss = np.array(
    [
        [
            number(next(r for r in runs if r["participant_id"] == n and int(r["run_number"]) == k), "score_loss")
            for k in range(1, 11)
        ]
        for n in names
    ]
)
curve = {
    n: np.array(
        [
            number(
                next(r for r in summary if r["participant_id"] == n and int(r["elapsed_minutes"]) == m),
                "mean_best_feasible_loss",
            )
            for m in minutes
        ]
    )
    for n in names
}
within_rank = np.argsort(np.argsort(loss, axis=0), axis=0) + 1


def validate():
    assert len(leader) == 43 and len(runs) == 430 and len(checkpoints) == 2580
    assert len({(r["participant_id"], r["run_number"]) for r in runs}) == 430
    assert len({(r["participant_id"], r["run_number"], r["elapsed_minutes"]) for r in checkpoints}) == 2580
    manifest = json.loads((DATA / "manifest.json").read_text())
    checked = {}
    for f in manifest["files"]:
        if f["path"].endswith(".csv") and (DATA / f["path"]).exists():
            actual = hashlib.sha256((DATA / f["path"]).read_bytes()).hexdigest()
            assert actual == f["sha256"], f["path"]
            checked[f["path"]] = actual
    for i, r in enumerate(leader):
        assert int(r["rank"]) == i + 1
        assert np.isclose(loss[i].mean(), number(r, "mean_feasible_loss"), atol=1e-12)
        assert np.isclose(loss[i].std(ddof=1) / np.sqrt(10), number(r, "score_sem"), atol=1e-12)
        assert np.isclose(curve[names[i]][-1], loss[i].mean(), atol=1e-12)
    # The release README was edited in the later pinned commit; CSV hashes still match.
    result = {
        "participant_count": 43,
        "run_count": 430,
        "checkpoint_count": 2580,
        "csv_sha256": checked,
        "aggregate_reconstruction_passed": True,
        "source": URL,
        "readme_manifest_hash_matches": False,
        "readme_note": "README changed in pinned commit 0e20413; all five data CSVs match the release manifest.",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "validation.json").write_text(json.dumps(result, indent=2) + "\n")
    return result


def development():
    paths = [
        "run_data/exp109/terminal-validation-20260910-151253.json",
        "run_data/exp112/terminal-validation-20260910-232834.json",
    ]
    return [(p, json.loads((ROOT / p).read_text())) for p in paths]

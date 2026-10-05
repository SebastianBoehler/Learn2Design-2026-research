"""Published Round 2 ranking diagnostics; no simulator or Objective calls.

Intermediate checkpoints are sampled upper bounds, so every early ranking here
is a ranking of the published observations, not an exact trajectory ranking.
"""
from __future__ import annotations

from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
INPUT = ROOT / "run_data/official_round2/53c672eca12d/competition_data/round2"
OUTPUT = ROOT / "run_data/review-20260930/optimization"
TIMES = (15, 30, 60, 120, 180, 240)


def read_csv(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def ranks(values):
    """One-based average ranks, with exact ties sharing their midpoint."""
    order = np.argsort(values, kind="stable")
    result = np.empty(len(values), dtype=float)
    i = 0
    while i < len(values):
        j = i + 1
        while j < len(values) and values[order[j]] == values[order[i]]:
            j += 1
        result[order[i:j]] = (i + 1 + j) / 2
        i = j
    return result


def correlation(left, right):
    return float(np.corrcoef(ranks(left), ranks(right))[0, 1])


def reversals(early, final, threshold=1e-3):
    i, j = np.triu_indices(len(early), k=1)
    a, b = early[i] - early[j], final[i] - final[j]
    keep = (np.abs(a) > threshold) & (np.abs(b) > threshold)
    return dict(eligible_pairs=int(keep.sum()),
                observed_reversals=int(((a * b < 0) & keep).sum()),
                minimum_absolute_gap=threshold)


def analyze():
    checkpoints = read_csv(INPUT / "checkpoints.csv")
    runs = read_csv(INPUT / "runs.csv")
    participants = sorted({row["participant_id"] for row in runs})
    assert len(participants) == 60 and len(runs) == 600
    assert len(checkpoints) == 3600
    matrix = {t: np.full((60, 10), np.nan) for t in TIMES}
    seen = set()
    for row in checkpoints:
        p, k, t = row["participant_id"], int(row["run_number"]), int(row["elapsed_minutes"])
        assert (p, k, t) not in seen
        seen.add((p, k, t))
        matrix[t][participants.index(p), k - 1] = float(row["best_feasible_loss"])
    assert all(np.isfinite(values).all() for values in matrix.values())
    final = matrix[240]
    for row in runs:
        assert final[participants.index(row["participant_id"]), int(row["run_number"]) - 1] == float(row["score_loss"])
    increases = []
    for a, b in zip(TIMES[:-1], TIMES[1:]):
        for i, k in np.argwhere(matrix[b] > matrix[a]):
            left, right = float(matrix[a][i, k]), float(matrix[b][i, k])
            assert np.float32(left) == np.float32(right)
            increases.append(dict(participant=participants[i], run_number=int(k + 1),
                                  earlier_minutes=a, later_minutes=b,
                                  increase=right - left, same_float32_value=True))
    top10 = np.argsort(final.mean(axis=1))[:10]
    winners = np.argmin(final, axis=0)
    records = []
    per_case = []
    for t in TIMES:
        early = matrix[t]
        final_winner_ranks = [float(ranks(early[:, k])[winners[k]]) for k in range(10)]
        choice = np.argmin(early, axis=0)
        regrets = final[choice, np.arange(10)] - final.min(axis=0)
        screening = {}
        for retain in (5, 10, 15, 30):
            omitted = []
            for k in range(10):
                # Stable tie handling is recorded; tied winners are all considered.
                kept = np.argsort(early[:, k], kind="stable")[:retain]
                tied = np.flatnonzero(final[:, k] == final[:, k].min())
                if not np.intersect1d(kept, tied).size:
                    omitted.append(k + 1)
            screening[str(retain)] = dict(omitted_final_winner_runs=omitted,
                                         count=len(omitted))
        pair_counts = [reversals(early[:, k], final[:, k]) for k in range(10)]
        records.append(dict(minutes=t,
            aggregate_rank_correlation=correlation(early.mean(axis=1), final.mean(axis=1)),
            final_top10_aggregate_rank_correlation=correlation(early.mean(axis=1)[top10], final.mean(axis=1)[top10]),
            per_topology_rank_correlation=[correlation(early[:, k], final[:, k]) for k in range(10)],
            final_winner_observed_ranks=final_winner_ranks,
            checkpoint_chosen_participant_final_regret=regrets.tolist(),
            mean_checkpoint_chosen_final_regret=float(regrets.mean()),
            hypothetical_screen=screening,
            observed_pair_counts=pair_counts))
        for k in range(10):
            per_case.append(dict(minutes=t, run_number=k + 1,
                final_winner=participants[winners[k]], final_winner_observed_rank=final_winner_ranks[k],
                checkpoint_winner=participants[choice[k]],
                checkpoint_winner_final_regret=float(regrets[k])))
    status = Counter((row["elapsed_minutes"], row["status"]) for row in checkpoints)
    best_times = [float(row["time_to_best_minutes"]) for row in runs]
    ours = [row for row in runs if row["participant_id"] == "s_boehler"]
    payload = dict(source=str(INPUT.relative_to(ROOT)),
        hashes={name: hashlib.sha256((INPUT / name).read_bytes()).hexdigest()
                for name in ("checkpoints.csv", "runs.csv", "seeds.csv")},
        validation=dict(participants=60, runs=600, checkpoints=3600,
                        exact_final_matches=True, monotonic_after_float32_rounding=True,
                        precision_only_increases=increases),
        intermediate_status_counts={f"{t}:{s}": n for (t, s), n in status.items()},
        late_record_counts=dict(all_after_180=sum(t > 180 for t in best_times),
            final_top10_after_180=sum(float(row["time_to_best_minutes"]) > 180 for row in runs if int(row["rank"]) <= 10),
            ours_after_180=sum(float(row["time_to_best_minutes"]) > 180 for row in ours)),
        records=records,
        limitations=["Early checkpoints are upper bounds unless individually exact.",
            "Screening is retrospective across different participant policies, not a tested within-policy scheduler.",
            "No competitors' source or per-chain states were released.",
            "The final-top10 subgroup is outcome-selected.",
            "Record times do not identify the magnitude or mechanism of late gains."])
    return payload, per_case


def plot(payload):
    plt.rcParams.update({"font.size": 10, "axes.spines.top": False,
                        "axes.spines.right": False, "figure.dpi": 160})
    records = payload["records"]
    times = [r["minutes"] for r in records]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), constrained_layout=True)
    for k in range(10):
        values = [r["final_winner_observed_ranks"][k] for r in records]
        axes[0].plot(times, values, marker="o", linewidth=1.3, alpha=.8, label=f"Run {k + 1}")
    axes[0].axhline(30.5, color="#9b3838", linestyle="--", linewidth=1)
    axes[0].set(xlabel="Published checkpoint (minutes)", ylabel="Observed rank of eventual best participant",
                title="Early screening can omit eventual winners", ylim=(40, 0))
    axes[0].legend(ncol=2, fontsize=8, loc="lower right")
    axes[1].plot(times, [r["aggregate_rank_correlation"] for r in records],
                 marker="o", color="#1d5d78", label="Correlation of ten-case participant means")
    axes[1].set(xlabel="Published checkpoint (minutes)", ylabel="Rank correlation with final means",
                title="Good aggregate ranking can hide decision errors", ylim=(0, 1.05))
    twin = axes[1].twinx()
    twin.plot(times, [r["mean_checkpoint_chosen_final_regret"] for r in records],
              marker="s", color="#a14628", label="Final regret from each checkpoint's winner")
    twin.set(ylabel="Mean signed-loss regret", ylim=(0, .3))
    handles, labels = axes[1].get_legend_handles_labels()
    h2, l2 = twin.get_legend_handles_labels()
    axes[1].legend(handles + h2, labels + l2, fontsize=8, loc="lower left")
    fig.suptitle("Round 2: 60 participants × 10 matched cases; measured published checkpoints", fontsize=12)
    fig.savefig(OUTPUT / "round2-screening.png")
    fig.savefig(OUTPUT / "round2-screening.svg")
    plt.close(fig)


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    payload, rows = analyze()
    (OUTPUT / "round2-ranking.json").write_text(json.dumps(payload, indent=2) + "\n")
    with (OUTPUT / "round2-selection-ledger.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    plot(payload)
    print(json.dumps(dict(validated=payload["validation"],
        output=str(OUTPUT), late_records=payload["late_record_counts"]), indent=2))


if __name__ == "__main__":
    main()

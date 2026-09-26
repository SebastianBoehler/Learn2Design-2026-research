"""Verified full-budget feasible curves and matched endpoints for overnight wave."""
import hashlib
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
RAW = ROOT / "run_data/overnight-wave/retained-20260924/arms"
LEDGER = ROOT / "lab/quota_dev/controls.json"
PRIOR = ROOT / "lab/overnight_wave/prior.json"
SOURCE = json.loads((ROOT / "run_data/overnight-wave/deployment.json").read_text())["source"]
STYLE = {
    "P": ("Portfolio", "#D55E00", "-"),
    "M": ("Memory", "#009E73", "-"),
    "T": ("Native twin", "#CC79A7", "-"),
    "N": ("Native control", "#343B45", "--"),
    "U": ("Fixed proposals", "#0072B2", "--"),
    "S": ("Submission 213", "#E69F00", "--"),
    "P-old": ("Previous P426", "#D55E00", ":"),
}
NAME = {"PORTFOLIO": "P", "MEMORY": "M", "NATIVE_TWIN": "T"}
plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "svg.fonttype": "none",
})


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def points(directory, expected_loss, expected_sha):
    path = directory / "curve.json"
    assert sha(path) == expected_sha, path
    best = math.inf
    series = []
    for event in json.loads(path.read_text()):
        seconds = float(event["seconds"])
        if seconds > 14400:
            continue
        for loss, feasible in zip(event["losses"], event["feasible"], strict=True):
            if feasible and loss is not None and math.isfinite(loss) and loss < best:
                best = float(loss)
                series.append((seconds / 60, best))
    assert series and math.isclose(best, expected_loss, abs_tol=1e-9), directory
    series.append((240, best))
    return series


inputs = {}
data = {seed: {} for seed in (423, 425, 426)}
for index in range(9):
    directory = RAW / str(index)
    result_path = directory / "result.json"
    receipt = json.loads((ROOT / f"run_data/overnight-wave/retention-arm-{index}.json").read_text())
    result = json.loads(result_path.read_text())
    assert result["status"] == "success" and result["source"] == SOURCE
    assert receipt["files"]["result.json"] == sha(result_path)
    seed = result["assignment"]["topology_seed"]
    method = NAME[result["method"]]
    curve_sha = result["files"]["curve.json"]
    assert receipt["files"]["curve.json"] == curve_sha
    inputs[str((directory / "curve.json").relative_to(ROOT))] = curve_sha
    data[seed][method] = (result["loss"], points(directory, result["loss"], curve_sha))

controls = json.loads(LEDGER.read_text())["controls"]
inputs[str(LEDGER.relative_to(ROOT))] = sha(LEDGER)
for row in controls:
    result_path = ROOT / row["result_path"]
    result = json.loads(result_path.read_text())
    assert sha(result_path) == row["result_sha256"]
    curve_sha = result["files"]["curve.json"]
    directory = result_path.parent
    inputs[str((directory / "curve.json").relative_to(ROOT))] = curve_sha
    data[row["topology_seed"]][row["method"]] = (
        row["loss"], points(directory, row["loss"], curve_sha))

prior = json.loads(PRIOR.read_text())
old_path = ROOT / prior["portfolio_426_result_path"]
old = json.loads(old_path.read_text())
assert sha(old_path) == prior["portfolio_426_result_sha256"]
old_sha = old["files"]["curve.json"]
inputs[str(old_path.with_name("curve.json").relative_to(ROOT))] = old_sha
data[426]["P-old"] = (old["loss"], points(old_path.parent, old["loss"], old_sha))

fig, axes = plt.subplots(2, 3, figsize=(15, 8))
for col, seed in enumerate((423, 425, 426)):
    panel = data[seed]
    for method in ("P", "M", "T", "N", "U", "S", "P-old"):
        if method not in panel:
            continue
        loss, curve = panel[method]
        label, color, line = STYLE[method]
        for ax in axes[:, col]:
            ax.step(*zip(*curve), where="post", label=f"{label}  {loss:+.3f}",
                    color=color, linestyle=line, linewidth=2 if line == "-" else 1.5)
            ax.scatter([240], [loss], color=color, s=18, zorder=5)
    axes[0, col].set_title(f"Topology {seed} · full scored horizon", weight="bold")
    axes[0, col].set_ylim(-.35, 2.5)
    axes[0, col].text(.02, .95, "Early losses above 2.5 cropped",
                      transform=axes[0, col].transAxes, va="top", fontsize=8,
                      color="#666666")
    axes[0, col].legend(loc="upper right", frameon=False, fontsize=8)
    axes[1, col].set_title("Same curves · late-loss detail", weight="bold")
    axes[1, col].set_ylim(-.35, .75)
    for ax in axes[:, col]:
        ax.set(xlim=(0, 244), xlabel="Scored time (minutes)")
        ax.set_xticks([0, 60, 120, 180, 240])
        ax.grid(axis="y", alpha=.18)
for ax in axes[:, 0]:
    ax.set_ylabel("Best feasible loss · lower is better")
fig.suptitle("Overnight wave · three measured topologies", y=.985,
             fontsize=15, weight="bold")
fig.text(.5, .025, "Nine validated four-hour A100 arms · frozen matched controls · "
         "P426-old is a repeat, not another topology", ha="center", fontsize=9)
fig.subplots_adjust(top=.91, bottom=.10, hspace=.32, wspace=.19)
for ext in ("png", "svg", "pdf"):
    fig.savefig(HERE / f"2026-09-25-overnight-wave-curves.{ext}",
                dpi=200, facecolor="white", bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 5.7))
methods = ("P", "M", "T", "N", "U", "S")
seeds = (423, 425, 426)
width = .13
for pos, method in enumerate(methods):
    values = [data[seed][method][0] if method in data[seed] else math.nan for seed in seeds]
    offsets = np.arange(len(seeds)) + (pos - 2.5) * width
    label, color, _ = STYLE[method]
    ax.bar(offsets, values, width=width, label=label, color=color, alpha=.9)
ax.axhline(0, color="#333333", linewidth=1)
ax.set_xticks(np.arange(len(seeds)), [str(seed) for seed in seeds])
ax.set(xlabel="Measured topology", ylabel="Four-hour best feasible loss · lower is better",
       ylim=(-.36, .5))
ax.set_title("Final loss by topology · policy effects do not transfer uniformly",
             weight="bold")
ax.legend(ncol=3, frameon=False, loc="upper center")
ax.grid(axis="y", alpha=.18)
fig.text(.5, .015, "S423 was never measured · repeated P426 excluded from the three-case mean",
         ha="center", fontsize=9)
fig.subplots_adjust(bottom=.14)
for ext in ("png", "svg", "pdf"):
    fig.savefig(HERE / f"2026-09-25-overnight-wave-endpoints.{ext}",
                dpi=200, facecolor="white", bbox_inches="tight")
plt.close(fig)

(HERE / "2026-09-25-overnight-wave.provenance.json").write_text(json.dumps({
    "inputs": inputs,
    "script_sha256": sha(Path(__file__)),
    "transform": "Post-step best physically feasible Objective loss at exact scored time; "
                 "terminal plateau extended to 240 minutes.",
    "limits": "Three reused development topologies; one new full run per policy and case; "
              "A100, not official H100/hidden evaluation. P426-old is replication evidence.",
}, indent=2) + "\n")

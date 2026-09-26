"""Compare the six completed flight arms with their historical controls."""
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
DEST = Path(__file__).resolve().parent
SOURCE = ROOT / "docs/research/evidence/2026-09-23-flight-evening-curves.json"
BASE = ROOT / "docs/research/evidence/2026-09-23-complete-incumbent-curves.json"
packet = json.loads(SOURCE.read_text())
controls = json.loads(BASE.read_text())["controls"]
styles = {
    "N": ("Native Adam", "#343B45", "--"),
    "U": ("Fixed proposals", "#0072B2", "--"),
    "DE": ("DE", "#CC79A7", "-"),
    "COUPLING": ("COUPLING", "#D55E00", "-"),
    "JOINT": ("JOINT", "#009E73", "-"),
}
plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "svg.fonttype": "none", "axes.titleweight": "bold",
})
assert all(a["status"] == "complete_validated" for a in packet["arms"])
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
for col, seed in enumerate((423, 424)):
    rows = [a for a in controls + packet["arms"]
            if a["assignment"]["topology_seed"] == seed]
    assert len(rows) == 5
    assert len({a["identity"]["base_hash"] for a in rows}) == 1
    by_method = {a["assignment"]["method"]: a for a in rows}
    assert set(by_method) == set(styles)
    for method, (label, color, linestyle) in styles.items():
        row = by_method[method]
        points = [(t / 60, v) for t, v in row["improvements"] if t <= 14400]
        assert points and points[-1][1] == row["loss"]
        assert all(a[0] <= b[0] and a[1] > b[1]
                   for a, b in zip(points, points[1:]))
        points.append((240, row["loss"]))
        x, y = zip(*points)
        for ax in axes[:, col]:
            ax.step(x, y, where="post", color=color, ls=linestyle, lw=2,
                    label=f"{label}  {row['loss']:.4f}")
            ax.scatter([240], [row["loss"]], color=color, s=22, zorder=5)
    axes[0, col].set(title=f"Topology {seed} · completed four-hour runs",
                     ylim=(-.3, 2.6))
    axes[0, col].text(.025, .96, "Early losses above 2.6 cropped",
                       transform=axes[0, col].transAxes, va="top",
                       fontsize=8, color="#666666")
    axes[0, col].legend(loc="upper right", frameon=False, fontsize=9)
    axes[1, col].set(title="Same curves · detailed loss range", ylim=(-.27, .65))
    for ax in axes[:, col]:
        ax.set(xlim=(0, 244), xlabel="Scored time (minutes)")
        ax.set_xticks([0, 60, 120, 180, 240])
        ax.grid(axis="y", alpha=.18)
for ax in axes[:, 0]:
    ax.set_ylabel("Best physically feasible loss · lower is better")
fig.suptitle("Flight search · both development topologies completed",
             fontsize=15, fontweight="bold", y=.985)
fig.text(.5, .035, "Native/fixed: historical matched controls. "
         "Submission 213 has no matched run on these cases.", ha="center", fontsize=9)
fig.text(.5, .012, "Exact feasible incumbent steps · snapshot " +
         packet["at"][:19] + " UTC · remote replay passed; local bulk replay pending",
         ha="center", fontsize=8, color="#555555")
fig.subplots_adjust(top=.91, bottom=.115, hspace=.34, wspace=.2)
name = "2026-09-23-flight-evening"
for ext in ("png", "svg", "pdf"):
    fig.savefig(DEST / f"{name}.{ext}", dpi=200, facecolor="white", bbox_inches="tight")
plt.close(fig)
(DEST / f"{name}.provenance.json").write_text(json.dumps({
    "snapshot_at": packet["at"],
    "inputs": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
               for p in (SOURCE, BASE)},
    "script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    "transform": "Post-step feasible incumbents through 14400 seconds; "
                 "terminal plateaus extended to budget; vertical cropping labeled.",
    "limits": "Two reused cases, one optimizer seed each, historical native/fixed "
              "controls; no matched submission 213 control or hidden-rank forecast.",
}, indent=2) + "\n")

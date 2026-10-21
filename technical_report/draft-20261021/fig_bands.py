"""Fig. 3: our best design per GraviTune band vs GraviTune's best physical design (re-scored on the same objective)."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OURS = {"broadband": -0.830, "29_166": -0.848, "supernova": -0.989, "post_merger": -0.991, "narrow_post_merger": -1.072,
        "continuous_1": -0.807, "continuous_2": -0.952, "continuous_3": -1.075, "continuous_4": -1.076, "continuous_5": -1.054,
        "continuous_6": -1.042, "continuous_7": -1.066, "continuous_8": -1.089, "continuous_9": -1.081, "continuous_10": -1.123,
        "166_954": -0.962, "954_5500": -0.968, "1379_2753": -1.054, "2753_4126": -1.065, "4126_5500": -1.074,
        "cosmology": -0.937, "4_8": -1.362, "5_10": -1.258, "5_29": -1.038, "5_1379": -0.596, "6_1000": -0.587}
gt = json.load(open("docs/research/data/2026-10-20-gravitune-bands-rescore.json"))["bands"]
grid = json.load(open("/Users/sebastianboehler/Documents/GitHub/differometor-fast/src/differometor_fast/data/gravitune_grids.json"))["grids"]

def gt_best(b):
    v = [gt[b]["full"]["all"]["best"]]
    vac = (gt[b].get("simplified") or {}).get("vac") or {}
    if isinstance(vac, dict) and vac.get("best") is not None:
        v.append(vac["best"])
    return min(v)

bands = sorted(OURS, key=lambda b: (grid[b]["lo_hz"], grid[b]["hi_hz"]))
labels = ["broadband" if b == "broadband" else b.replace("continuous_", "cw").replace("narrow_post_merger", "narrow PM")
          .replace("post_merger", "post-merger").replace("_", "–") for b in bands]
x = range(len(bands))
plt.rcParams.update({"font.size": 7, "font.family": "serif"})
fig, ax = plt.subplots(figsize=(7.0, 2.0))
for i, b in zip(x, bands):
    ax.plot([i, i], [gt_best(b), OURS[b]], color="#c3c2b7", lw=1.2, zorder=1)
ax.scatter(x, [gt_best(b) for b in bands], marker="s", s=14, color="#eb6834", label="GraviTune best (re-scored)", zorder=2)
ax.scatter(x, [OURS[b] for b in bands], marker="o", s=16, color="#2a78d6", label="ours, best (2 h runs)", zorder=3)
ax.axhline(0, color="#8a8a85", lw=0.6)
ax.set_xticks(list(x)); ax.set_xticklabels(labels, rotation=55, ha="right")
ax.set_ylabel("loss (lower is better)")
ax.grid(axis="y", color="#e6e6e3", lw=0.5); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(frameon=False, loc="upper right", ncol=2)
fig.tight_layout(pad=0.3)
fig.savefig("technical_report/draft-20261021/fig_bands.pdf"); fig.savefig("technical_report/draft-20261021/fig_bands.png", dpi=200)
print({b: (round(gt_best(b), 3), OURS[b]) for b in bands})

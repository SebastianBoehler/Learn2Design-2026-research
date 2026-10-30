"""Retrospective early-ranking calibration; no prospective efficacy claims."""

import json
import numpy as np
from data import OUT, names, curve, minutes, development, validate

validate()
rows = []
for minute in [15, 30, 60, 120, 180]:
    values = np.array([curve[n][list(minutes).index(minute)] for n in names])
    assert np.isfinite(values).all() and len(np.unique(values)) == len(values)
    ranks = np.argsort(np.argsort(values)) + 1
    concordant = sum(bool(values[i] < values[j]) for i in range(43) for j in range(i + 1, 43))
    rows.append(
        dict(
            minutes=minute,
            spearman_with_final=float(np.corrcoef(np.arange(1, 44), ranks)[0, 1]),
            pair_order_agreement=concordant / 903,
            eventual_top10_in_early_top10=int(sum(ranks[:10] <= 10)),
            eventual_top5_in_early_top5=int(sum(ranks[:5] <= 5)),
            eventual_top5_early_ranks=ranks[:5].tolist(),
        )
    )
local = []
for path, receipt in development():
    for result in receipt["results"]:
        arms = {r["method"]: r for r in result["rows"]}
        control = "rank4" if "rank4" in arms else "control"
        deltas = {
            t: arms["rank4_mixed_age"]["checkpoints"][t] - arms[control]["checkpoints"][t]
            for t in ["3600", "7200", "14400"]
        }
        local.append(dict(receipt=path, topology=result["topology"], control=control, candidate_minus_control=deltas))
output = dict(
    official_ranking=rows,
    local_comparisons=local,
    limitations=[
        "Retrospective calibration across 43 different methods, not within-family variant validation.",
        "Official early ranks aggregate ten matched topologies; fewer-topology screens have more uncertainty.",
        "Early checkpoints can be sampled upper bounds.",
        "Both EXP109 reference pairs rank the candidate worse at one hour, better at four hours.",
        "Preserve the nominal four-hour event schedule; short prefixes cannot test inactive late interventions.",
    ],
)
(OUT / "early-signal-calibration.json").write_text(json.dumps(output, indent=2) + "\n")
print(json.dumps(output, indent=2))

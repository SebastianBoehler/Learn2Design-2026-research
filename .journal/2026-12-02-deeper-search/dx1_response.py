"""Measure both designated arm contributions on archived DX1 template candidates."""

import json
from pathlib import Path
import sys

import jax
import numpy as np

from lab.agentkit.paths import CAMPAIGN_DATA
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from response_calibration import calibrate

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "lab/dx1"))
from template import MIR, roles, templates  # noqa: E402


def measure(path):
    archived = [json.loads(line) for line in path.read_bytes().splitlines()]
    eligible = [i for i, row in enumerate(archived) if row["n_hard_gt_1MW"] >= 2]
    if not eligible:
        return dict(source=str(path), status="no two-bright-component candidate")
    i = min(eligible, key=lambda ix: archived[ix]["best"])
    row = calibrate(path, row_index=i)
    if abs(row["loss_delta"]) >= 1e-4 or row["signal_relative_error"] >= 1e-6:
        raise ValueError(f"{path}: stock calibration mismatch")
    template = templates(row["topology"])[archived[i]["template"]]
    r, c = template["center"]
    itms = [f"{MIR[side]}{r}{c}" for side in template["arms"]]
    etms = roles(template)["etm"]
    contributions = np.asarray(row["contributions_real"]) + 1j * np.asarray(row["contributions_imag"])
    names = row["source_targets"]
    indices = [next(j for j, name in enumerate(names) if set(name.split("_")) == {itm, etm})
               for itm, etm in zip(itms, etms, strict=True)]
    left, right = contributions[indices]
    residual = np.delete(contributions, indices, axis=0).sum(axis=0)
    a, b, both, rest = (float(np.linalg.norm(s)) for s in (left, right, left + right, residual))
    row.update(status="success", arms=[names[j] for j in indices], template=template, arm_norms=[a, b],
               arm_sum_norm=both, residual_norm=rest,
               weaker_stronger_ratio=min(a, b) / max(a, b) if max(a, b) else None,
               coherent_fraction=both / (a + b) if a + b else None)
    return row


if __name__ == "__main__":
    jax.config.update("jax_enable_x64", True)
    source = CAMPAIGN_DATA / "dx1-20261130/tstarts"
    for case in ("c2", "c8", "c9"):
        row = measure(source / f"tstarts-{case}.jsonl")
        print(case, {k: row.get(k) for k in ("status", "stock_sensitivity_loss", "weaker_stronger_ratio",
                                             "coherent_fraction", "feasible", "power_max")}, flush=True)
        write_json_durable_no_clobber(Path(__file__).with_name(f"dx1-response-{case}.json"), row)

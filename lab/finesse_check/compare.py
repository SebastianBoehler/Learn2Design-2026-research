"""Finesse 3 evaluation of the setups dumped by reference.py, compared with differometor.

    .venv-finesse/bin/python -m lab.finesse_check.compare lab/finesse_check/out/ref/*.json \
        --out lab/finesse_check/out/compare.jsonl

Sensitivity follows differometor.utils.sensitivity_qamplfreq_noise:
  S(f) = sqrt(q(f)^2 + (4e-9 |T_am(f)|)^2 + (1e-8 f |T_fm(f)|)^2) / max(|T_h(f)|, floor)
with T the photocurrent transfer (single diode, or diode0 - diode1 when the setup has a qhd).
"""

import argparse
import json
from pathlib import Path

import numpy as np
from finesse.analysis.actions import Sweep

from lab.finesse_check.translate import build_model, fname, open_dbs_ports


def run_mode(setup, freqs, homodyne, powers=False):
    m, info = build_model(setup, with_power_detectors=powers)
    sol = m.run(Sweep(m.fsig.f, np.asarray(freqs, float), False))
    sig = [np.asarray(sol["sig_" + fname(d)]) for d in info["detectors"]]
    tf = sig[0] - sig[1] if homodyne else sig[0]
    out = dict(
        tf=tf,
        qnoise=[np.asarray(sol["qn_" + fname(q)]) for q in info["qnoise"]],
        det_dc=[float(np.asarray(sol["dc_" + fname(d)])[0]) for d in info["detectors"]],
    )
    if powers:
        out["port_power"] = {
            k: float(np.real(np.asarray(sol["pw_" + fname(k.replace(".", "__"))])[0])) for k in info["power_ports"]
        }
    return out


def side_powers(port_power, setup):
    """differometor.utils.calculate_powers grouping: hard = max over the dominant side of each
    mirror/beamsplitter, soft = the other side plus every circulator port."""
    hard, soft = [], []
    for name, d in setup["nodes"].items():
        c = d["component"]
        pw = lambda ports: max(port_power[f"{name}.{p}.{io}"] for p in ports for io in ("in", "out"))
        if c == "mirror":
            a, b = pw(["left"]), pw(["right"])
        elif c == "beamsplitter":
            a, b = pw(["left", "top"]), pw(["right", "bottom"])
        elif c == "directional_beamsplitter":
            soft += [port_power[f"{name}.{p}.{io}"] for p in ("left", "top", "right", "bottom") for io in ("in", "out")]
            continue
        else:
            continue
        hard.append(max(a, b))
        soft.append(min(a, b))
    return hard, soft


def evaluate(ref):
    freqs = np.asarray(ref["freqs"])
    hom, floor = ref["homodyne"], ref["signal_floor"]
    q = run_mode(ref["setups"][0], freqs, hom, powers=True)
    am = run_mode(ref["setups"][1], freqs, hom)
    fm = run_mode(ref["setups"][2], freqs, hom)
    qn = q["qnoise"][0]
    sens = np.sqrt(qn**2 + (np.abs(am["tf"]) * 4e-9) ** 2 + (np.abs(fm["tf"]) * freqs * 1e-8) ** 2)
    sens = sens / np.maximum(np.abs(q["tf"]), floor)
    return dict(
        sens=sens,
        q_noise=qn,
        q_tf=np.abs(q["tf"]),
        am_tf=np.abs(am["tf"]),
        fm_tf=np.abs(fm["tf"]),
        port_power=q["port_power"],
        det_dc=q["det_dc"],
        n_qnoise=len(q["qnoise"]),
    )


def rel(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.max(np.abs(a / b - 1)))


def classical_terms(fin, d, freqs):
    """AM/FM noise terms: their share of the total noise numerator (differometor) and the
    Finesse-differometor difference of each term as a fraction of that total."""
    q = np.asarray(d["q_noise"])[0]
    am_d, fm_d = 4e-9 * np.asarray(d["am_tf_abs"]), 1e-8 * freqs * np.asarray(d["fm_tf_abs"])
    total = np.sqrt(q**2 + am_d**2 + fm_d**2)
    am_f, fm_f = 4e-9 * fin["am_tf"], 1e-8 * freqs * fin["fm_tf"]
    return dict(
        am_share_max=float(np.max(am_d / total)),
        fm_share_max=float(np.max(fm_d / total)),
        am_diff_of_total=float(np.max(np.abs(am_f - am_d) / total)),
        fm_diff_of_total=float(np.max(np.abs(fm_f - fm_d) / total)),
    )


def reordered(ref):
    """Same setups with nodes and edges in reverse order: identical physics, different matrix
    ordering, so the spread between the two Finesse runs measures solver round-off."""
    out = dict(ref, setups=[])
    for s in ref["setups"]:
        nodes = dict(reversed(list(s["nodes"].items())))
        dets = [n for n, d in s["nodes"].items() if d["component"] == "detector"]
        for n in dets:  # keep the detector order (diode0 - diode1) of the original
            nodes[n] = nodes.pop(n)
        out["setups"].append(dict(nodes=nodes, edges=dict(reversed(list(s["edges"].items())))))
    return out


def compare(ref, voy_fin=None):
    fin = evaluate(ref)
    alt = evaluate(reordered(ref))
    d = ref["diff"]
    row = dict(
        name=ref["name"],
        topology=ref.get("topology"),
        band=ref.get("band"),
        open_dbs_ports=open_dbs_ports(ref["setups"][0]),
        sens_rel_max=rel(fin["sens"], ref["sens"]),
        q_noise_rel_max=rel(fin["q_noise"], np.asarray(d["q_noise"])[0]),
        q_tf_rel_max=rel(fin["q_tf"], d["q_tf_abs"]),
        **classical_terms(fin, d, np.asarray(ref["freqs"])),
        sens_order_spread=rel(alt["sens"], fin["sens"]),
        q_noise_order_spread=rel(alt["q_noise"], fin["q_noise"]),
        q_tf_order_spread=rel(alt["q_tf"], fin["q_tf"]),
        sens_rel_max_reordered=rel(alt["sens"], ref["sens"]),
    )
    pd, pf = d["port_power"], fin["port_power"]
    keys = [k for k in pf if k in pd]
    pmax = max(max(pd[k] for k in keys), 1e-300)
    dp = [abs(pf[k] - pd[k]) for k in keys]
    i = int(np.argmax(dp))
    row.update(
        power_abs_max=float(dp[i]),
        power_abs_max_port=keys[i],
        power_rel_to_max=float(dp[i] / pmax),
        power_max_port=max(pf.values()),
    )
    rel_big = [abs(pf[k] / pd[k] - 1) for k in keys if pd[k] > 1e-6 * pmax]
    row["power_rel_max_significant"] = float(max(rel_big)) if rel_big else 0.0
    hard, soft = side_powers(pf, ref["setups"][0])
    lim = ref.get("limits", dict(hard=3.5e6, soft=2e3, detector=1e-2))
    row.update(
        hard_max_fin=max(hard),
        soft_max_fin=max(soft),
        det_max_fin=max(fin["det_dc"]),
        hard_max_diff=max(d["hard"]),
        soft_max_diff=max(d["soft"]),
        det_max_diff=max(d["detector"]),
    )
    row["feasible_fin"] = bool(
        max(hard) <= lim["hard"] and max(soft) <= lim["soft"] and max(fin["det_dc"]) <= lim["detector"]
    )
    if "target" in ref:
        row["loss_diff"] = ref["loss"]
        row["stored"] = ref["stored"]
        row["loss_fin_vs_diff_target"] = float(np.mean(np.log10(fin["sens"] / np.asarray(ref["target"]))))
        if voy_fin is not None:
            row["loss_fin"] = float(np.mean(np.log10(fin["sens"] / voy_fin)))
            row["loss_fin_reordered"] = float(np.mean(np.log10(alt["sens"] / voy_fin)))
    return row, fin


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("refs", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--curves", default="lab/finesse_check/out/curves")
    a = ap.parse_args()
    refs = sorted(a.refs, key=lambda p: (not Path(p).name.startswith("voyager"), p))
    voy = {}
    Path(a.curves).mkdir(parents=True, exist_ok=True)
    with open(a.out, "w") as fh:
        for p in refs:
            ref = json.loads(Path(p).read_text())
            row, fin = compare(ref, voy.get(ref.get("band") or "broadband"))
            if ref["name"].startswith("voyager"):
                voy[ref.get("band") or "broadband"] = fin["sens"]
                row["loss_fin_voyager_vs_diff"] = float(np.mean(np.log10(fin["sens"] / np.asarray(ref["sens"]))))
            np.savez(
                Path(a.curves) / f"{ref['name']}.npz",
                freqs=ref["freqs"],
                sens_fin=fin["sens"],
                sens_diff=ref["sens"],
                q_fin=fin["q_noise"],
                q_diff=np.asarray(ref["diff"]["q_noise"])[0],
                tf_fin=fin["q_tf"],
                tf_diff=ref["diff"]["q_tf_abs"],
            )
            fh.write(json.dumps(row) + "\n")
            fh.flush()
            print(
                json.dumps({k: (float(f"{v:.3e}") if isinstance(v, float) else v) for k, v in row.items()}), flush=True
            )


if __name__ == "__main__":
    main()

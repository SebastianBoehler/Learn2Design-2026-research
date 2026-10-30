"""Per-design mechanism metrics, motif features and broadband-vs-band parameter comparisons.

Reads the run.py outputs (one JSON + npz per design) and writes one table:

    .venv/bin/python -m lab.mechanism.metrics --dirs D/broadband D/t1 --out D/metrics.json
"""

from __future__ import annotations

import argparse
import glob
import json
from pathlib import Path

import numpy as np

from lab.mechanism.bound import coherent_floor, stored_energy

HARD, SOFT = 3.5e6, 2e3
ACTIVE = 0.05  # loss increase that marks an ablated element as active


def load(dirs):
    out = {}
    for d in dirs:
        for f in sorted(glob.glob(f"{d}/*.json")):
            s = json.loads(Path(f).read_text())
            s["_npz"] = f[:-5] + ".npz"
            out[s["id"]] = s
    return out


def _cell(name):
    """Grid cell of a component name ('mr12' -> '12', 'center31' -> '31', 'm24' -> boundary '24')."""
    digits = "".join(ch for ch in name if ch.isdigit())
    return digits[-2:]


def center_types(topology):
    inner = topology.split("-")[0]
    cells = [f"{r}{c}" for r in (1, 2, 3) for c in (1, 2, 3)]
    return {c: ("dbs" if ch in "EFGH" else "bs") for c, ch in zip(cells, inner)}


def design_metrics(s):
    a = np.load(s["_npz"])
    keep = list(a["keep"])
    labels = [(r["op"], r["target"]) for r in s["ablations"]]
    row = lambda lab: keep.index(labels.index(lab))
    base, loss = row(("base", "base")), s["loss"]
    pp = a["port_power"][base]
    e_all = stored_energy(s["spaces"], pp)
    e_arm = stored_energy(s["spaces"], pp, min_length=1000.0)
    floor = coherent_floor(a["freqs"], a["target"], e_all)
    comps = s["components"]
    optical = [c for c in comps if c["kind"] != "dbs"]
    d = {(r["op"], r["target"]): r["loss"] - loss for r in s["ablations"]}
    active = [c["name"] for c in comps if d.get(("transparent", c["name"]), 0) > ACTIVE]
    mech = [c for c in comps if c["mass"] is not None and d.get(("rigid", c["name"]), 0) > ACTIVE]
    ctype = center_types(s["topology"])
    arms = []
    for sp in s["spaces"]:
        p = 0.5 * (pp[sp["ports"][0]] + pp[sp["ports"][1]])
        if sp["length"] >= 1000 and p >= 1e5:
            u, v = sp["name"].split("_")
            arms.append(
                dict(
                    name=sp["name"],
                    length=sp["length"],
                    power=float(p),
                    ends=[
                        ctype.get(_cell(u), "boundary") if u.startswith(("mr", "ml", "mt", "mb")) else "boundary",
                        ctype.get(_cell(v), "boundary") if v.startswith(("mr", "ml", "mt", "mb")) else "boundary",
                    ],
                )
            )
    q, tot = a["q"][0], a["total"][labels.index(("base", "base"))]
    rig = row(("rigid", "ALL"))
    sig_gain = np.log10(a["signal"][0] / a["signal"][rig])
    noise_gain = np.log10(a["qnoise"][0] / a["qnoise"][rig])
    lasers = [c for c in s["ablations"] if c["op"] == "off" and c["kind"] == "power"]
    sq = [c for c in s["ablations"] if c["op"] == "off" and c["kind"] == "db"]
    return dict(
        id=s["id"],
        arm=s["arm"],
        band=s["band"] or "broadband",
        topology_seed=s["topology_seed"],
        topology=s["topology"],
        homodyne=s["homodyne"],
        loss=loss,
        stored=s["stored"],
        feasible=s["feasible"],
        energy_MWkm=e_all / 1e9,
        energy_arms_MWkm=e_arm / 1e9,
        coherent_floor=floor,
        gap=loss - floor,
        n_hot=sum(c["power"] > 1e6 for c in optical),
        n_cap=sum(c["power"] > 0.97 * HARD for c in optical),
        max_soft_frac=max(c["soft"] for c in optical) / SOFT,
        dbs_max_power=max([c["power"] for c in comps if c["kind"] == "dbs"] or [0.0]),
        n_arms=len(arms),
        arms=arms,
        arm_dbs_ends=sum(e == "dbs" for r in arms for e in r["ends"]),
        n_active=len(active),
        active=active,
        n_active_dbs_cells=len({_cell(n) for n in active} & {c for c, t in ctype.items() if t == "dbs"}),
        n_mech=len(mech),
        mech=[dict(name=c["name"], mass=c["mass"], power=c["power"], d=d[("rigid", c["name"])]) for c in mech],
        light_hot=[
            dict(name=c["name"], mass=c["mass"], power=c["power"])
            for c in optical
            if c["mass"] is not None and c["mass"] < 0.1 and c["power"] > 1e4
        ],
        d_rigid_all=d[("rigid", "ALL")],
        d_rigid_light=d[("rigid", "LIGHT")],
        d_rigid_heavy=d[("rigid", "HEAVY")],
        lasers_on=sum(1 for r in lasers if r["loss"] - loss > ACTIVE),
        squeezer_max_d=max([abs(r["loss"] - loss) for r in sq] or [0.0]),
        quantum_share=float(np.mean(10 ** (2 * q) / 10 ** (2 * tot))),
        mech_signal_gain=float(np.mean(sig_gain)),
        mech_noise_gain=float(np.mean(noise_gain)),
        extras=s.get("extras", []),
    )


def _wrap(t, period=180.0):
    return (np.asarray(t) + period / 2) % period - period / 2


def param_diff(s1, s2):
    """Per parameter class: changes between two designs of the same topology (same key order)."""
    assert s1["keys"] == s2["keys"]
    x1, x2 = np.asarray(s1["x"]), np.asarray(s2["x"])
    prop = np.array([k.split("|")[-1].strip("'\"() ,").split("'")[-1] for k in s1["keys"]])
    out = {}
    t = prop == "tuning"
    out["tuning_deg"] = np.abs(_wrap(x1[t] - x2[t]))
    r = prop == "reflectivity"
    lr = lambda v: np.where(v > 0.5, np.log10(np.clip(1 - v, 1e-13, 1)), np.log10(np.clip(v, 1e-13, 1)))
    out["refl_decades"] = np.abs(lr(x1[r]) - lr(x2[r])) + 13 * ((x1[r] > 0.5) != (x2[r] > 0.5))
    for name, q in (("length_decades", "length"), ("mass_decades", "mass")):
        m = prop == q
        out[name] = np.abs(np.log10(x1[m]) - np.log10(x2[m]))
    m = prop == "power"
    out["laser_W"] = np.abs(x1[m] - x2[m])
    return out


def transfer_table(summ):
    """Band design (t1A/t2A) vs the broadband R3 design of the same topology."""
    rows = []
    bb = {s["topology_seed"]: s for s in summ.values() if s["arm"] == "R3"}
    for s in summ.values():
        if s["arm"] not in ("t1A", "t1B", "t1B8", "t1C", "t2A") or s["topology_seed"] not in bb:
            continue
        r = bb[s["topology_seed"]]
        pdiff = param_diff(s, r)
        act = lambda z: {
            c["name"]
            for c in z["components"]
            if any(
                a["op"] == "transparent" and a["target"] == c["name"] and a["loss"] - z["loss"] > ACTIVE
                for a in z["ablations"]
            )
        }
        hot = lambda z: {c["name"] for c in z["components"] if c["power"] > 1e5}
        j = lambda A, B: len(A & B) / max(len(A | B), 1)
        rows.append(
            dict(
                id=s["id"],
                arm=s["arm"],
                band=s["band"],
                topology_seed=s["topology_seed"],
                loss=s["loss"],
                bb_loss=r["loss"],
                jaccard_active=j(act(s), act(r)),
                jaccard_hot=j(hot(s), hot(r)),
                **{f"median_{k}": float(np.median(v)) if len(v) else None for k, v in pdiff.items()},
                **{
                    f"frac_moved_{k}": float(np.mean(v > th)) if len(v) else None
                    for (k, v), th in zip(pdiff.items(), (0.01, 0.1, 0.01, 0.05, 1.0))
                },
                extras=s.get("extras", []),
            )
        )
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dirs", nargs="+", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    summ = load(a.dirs)
    table = [design_metrics(s) for s in summ.values()]
    out = dict(designs=table, transfer=transfer_table(summ))
    Path(a.out).write_text(json.dumps(out, indent=1, default=float))
    print(f"{len(table)} designs, {len(out['transfer'])} transfer rows -> {a.out}")


if __name__ == "__main__":
    main()

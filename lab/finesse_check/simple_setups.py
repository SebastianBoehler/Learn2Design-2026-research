"""Small differometor setups for validating the Finesse translator (runs in .venv).

fp-detuned     laser -> ITM -4 km- ETM, 40 kg free masses, detuned (optical spring), DC readout
               in transmission.  Textbook check: resonant build-up at zero detuning.
shot           laser -> transparent mirror -> photodiode.  Textbook: q = sqrt(2 h nu P).
mich-sqz       Michelson with dark-port DC readout through a circulator, 10 dB squeezed vacuum
               injected via the circulator, free masses on all optics.
mich-open      the same Michelson with the squeezer removed: the circulator port that feeds the
               interferometer is open (differometor injects no vacuum there; Finesse does).

  .venv/bin/python -m lab.finesse_check.simple_setups --out lab/finesse_check/out/ref
"""

import argparse
import json
from pathlib import Path

import jax

jax.config.update("jax_enable_x64", True)
import jax.numpy as jnp  # noqa: E402
import numpy as np  # noqa: E402
from differometor.setups import Setup  # noqa: E402

from lab.finesse_check.reference import serialize, simulate_setups  # noqa: E402


def _signals(S, mode, spaces, lasers):
    if mode == "space_modulation":
        for name, phase in spaces:
            S.add("signal", "s" + name.replace("_", ""), target=name, phase=phase)
    for l in lasers:
        if mode == "amplitude_modulation":
            S.add("signal", "a" + l, target=f"{l}_amplitude", amplitude=(f"{l}_power", jnp.sqrt))
        elif mode == "frequency_modulation":
            S.add("signal", "f" + l, target=f"{l}_frequency")


def fp(mode, tuning=0.002):
    S = Setup()
    S.add("frequency", "f")
    S.add("laser", "l0", power=10)
    S.add("mirror", "itm", reflectivity=0.986, loss=5e-6, tuning=0)
    S.add("mirror", "etm", reflectivity=1 - 5e-6 - 1e-3, loss=5e-6, tuning=tuning)
    S.add("free_mass", "itmsus", mass=40, target="itm")
    S.add("free_mass", "etmsus", mass=40, target="etm")
    S.space("l0", "itm", length=1)
    S.space("itm", "etm", length=4000)
    S.add("detector", "det", target="etm", port="right", direction="out")
    S.add("qnoised", "noise", target="etm", port="right", direction="out")
    _signals(S, mode, [("itm_etm", 0)], ["l0"])
    return S


def shot(mode):
    S = Setup()
    S.add("frequency", "f")
    S.add("laser", "l0", power=1)
    S.add("mirror", "m", reflectivity=0.0, loss=5e-6)
    S.space("l0", "m", length=1)
    S.add("detector", "det", target="m", port="right", direction="out")
    S.add("qnoised", "noise", target="m", port="right", direction="out")
    _signals(S, mode, [("l0_m", 0)], ["l0"])
    return S


def mich(mode, squeezer=True):
    S = Setup()
    S.add("frequency", "f")
    S.add("laser", "l0", power=20)
    S.add("beamsplitter", "bs", reflectivity=0.5, loss=5e-6, tuning=0)
    S.add("mirror", "mx", reflectivity=1 - 5e-6, loss=5e-6, tuning=45.5)
    S.add("mirror", "my", reflectivity=1 - 5e-6, loss=5e-6, tuning=0)
    S.add("mirror", "mout", reflectivity=0.0, loss=5e-6)
    S.add("directional_beamsplitter", "dbs")
    for n in ("bs", "mx", "my"):
        S.add("free_mass", n + "sus", mass=0.5, target=n)
    S.space("l0", "bs", length=1)
    S.space("bs", "mx", length=1000, source_port="right")
    S.space("bs", "my", length=1000, source_port="top")
    S.space("bs", "dbs", length=1, source_port="bottom", target_port="right")
    S.space("dbs", "mout", length=1, source_port="bottom")
    if squeezer:
        S.add("squeezer", "sq", db=10, angle=90)
        S.space("sq", "dbs", length=1, target_port="left")
    S.add("detector", "det", target="mout", port="right", direction="out")
    S.add("qnoised", "noise", target="mout", port="right", direction="out")
    _signals(S, mode, [("bs_mx", 0), ("bs_my", 180)], ["l0"])
    return S


CASES = {"fp-detuned": fp, "shot": shot, "mich-sqz": mich, "mich-open": lambda m: mich(m, squeezer=False)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="lab/finesse_check/out/ref")
    a = ap.parse_args()
    freqs = jnp.logspace(jnp.log10(20), jnp.log10(5000), 50)
    for name, fn in CASES.items():
        setups = [fn(m) for m in ("space_modulation", "amplitude_modulation", "frequency_modulation")]
        sens, parts = simulate_setups(setups, freqs, False, 1e-20)
        ref = dict(
            name=f"simple-{name}",
            band=None,
            homodyne=False,
            signal_floor=1e-20,
            freqs=np.asarray(freqs).tolist(),
            sens=np.asarray(sens).ravel().tolist(),
            diff=parts,
            setups=[serialize(S) for S in setups],
        )
        Path(a.out, f"simple-{name}.json").write_text(json.dumps(ref))
        print(name, "q_noise[0]", parts["q_noise"][0][0], "max port power", max(parts["port_power"].values()))


if __name__ == "__main__":
    main()

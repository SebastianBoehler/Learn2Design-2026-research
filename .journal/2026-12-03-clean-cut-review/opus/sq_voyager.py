"""Positive control: does squeezer db change the Voyager reference quantum noise in differometor?"""
import numpy as np, jax; jax.config.update("jax_enable_x64", True)
from differometor.setups import voyager
from differometor.simulate import run_setups
from differometor.utils import calculate_sensitivities, sensitivity_qamplfreq_noise
freqs = np.logspace(np.log10(5), np.log10(5000), 50).reshape(1, -1)
def sens(db, angle=0):
    ss = [voyager(mode=m)[0] for m in ("space_modulation", "amplitude_modulation", "frequency_modulation")]
    for s in ss:
        for n, d in s.nodes(data=True):
            if d.get("component") == "squeezer":
                d["properties"]["db"] = db; d["properties"]["angle"] = angle
    res = run_setups(ss, freqs)
    return np.asarray(calculate_sensitivities(res, sensitivity_qamplfreq_noise, freqs, True, 0.0)).ravel(), np.abs(np.asarray(res[0][2])).ravel()
s10, q10 = sens(10); s0, q0 = sens(0)
print("Voyager q-noise ratio 10dB/0dB min/median/max:", (q10 / q0).min(), np.median(q10 / q0), (q10 / q0).max())
print("Voyager sensitivity ratio min/median/max:", (s10 / s0).min(), np.median(s10 / s0), (s10 / s0).max())

"""Export pygwinc's Voyager budget as per-test-mass displacement noise (Oct 21, post-competition).

Runs in a separate venv with pygwinc (`uv pip install gwinc`; tested with gwinc 0.6.2):

    <gwinc-venv>/bin/python -I lab/realistic_noise/gwinc_export.py lab/realistic_noise/data/voyager_gwinc.json

Each strain term h(f) of the four-test-mass Michelson becomes the displacement of one average test mass,
x_TM = h L / 2 (four incoherent masses, DARM = 2 x_TM). The quantum term and the total are kept as strain
for the cross-check of the differometor Voyager reference. Beam radii and the parameters used by the
scaling laws in budget.py are exported alongside.
"""

import json
import sys

import numpy as np
import gwinc
from gwinc.ifo.noises import arm_cavity

GROUPS = {
    "coating": ["CoatingBrownian", "CoatingThermoOptic"],
    "substrate": ["SubstrateBrownian", "SubstrateThermoElastic"],
    "suspension": ["SuspensionThermal"],
    "seismic": ["Seismic"],
    "newtonian": ["Newtonian"],
}


def main(out):
    f = np.logspace(0, np.log10(6000), 400)
    budget = gwinc.load_budget("Voyager", freq=f)
    trace = budget.run()
    ifo = budget.ifo
    L = float(ifo.Infrastructure.Length)
    terms = {n.name: np.nan_to_num(n.asd) for n in trace}
    disp = {g: (np.sqrt(sum(terms[k] ** 2 for k in ks)) * L / 2).tolist() for g, ks in GROUPS.items()}
    cav = arm_cavity(ifo)
    stage = ifo.Suspension.Stage[0]
    data = dict(
        source=f"pygwinc {gwinc.__version__} Voyager budget",
        freq=f.tolist(),
        arm_length=L,
        displacement_per_test_mass=disp,
        strain=dict(
            total=trace.asd.tolist(),
            quantum=terms["Quantum"].tolist(),
            classical=np.sqrt(sum(terms[k] ** 2 for ks in GROUPS.values() for k in ks)).tolist(),
        ),
        params=dict(
            mass=float(stage.Mass),
            temperature=float(ifo.Materials.Substrate.Temp),
            wavelength=float(ifo.Laser.Wavelength),
            mass_radius=float(ifo.Materials.MassRadius),
            mass_thickness=float(ifo.Materials.MassThickness),
            beam_itm=float(cav.wBeam_ITM),
            beam_etm=float(cav.wBeam_ETM),
            phi_high=float(ifo.Materials.Coating.Phihighn),
            phi_low=float(ifo.Materials.Coating.Philown),
            y_high=float(ifo.Materials.Coating.Yhighn),
            y_low=float(ifo.Materials.Coating.Ylown),
            y_substrate=float(ifo.Materials.Substrate.MirrorY),
            optics_loss=float(ifo.Optics.Loss),
            pd_efficiency=float(ifo.Optics.PhotoDetectorEfficiency),
            squeezing_db=float(ifo.Squeezer.AmplitudedB),
            injection_loss=float(ifo.Squeezer.InjectionLoss),
        ),
    )
    with open(out, "w") as fh:
        json.dump(data, fh)


if __name__ == "__main__":
    main(sys.argv[1])

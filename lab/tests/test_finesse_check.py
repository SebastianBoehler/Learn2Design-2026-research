"""Translator checks for lab/finesse_check (needs Finesse 3: run with .venv-finesse/bin/python -m pytest)."""
import numpy as np
import pytest

pytest.importorskip("finesse")
from finesse.analysis.actions import Noxaxis  # noqa: E402

from lab.finesse_check.translate import build_model, fname, open_dbs_ports  # noqa: E402

H, NU = 6.62607015e-34, 299792458.0 / 1064e-9


def _setup(nodes, edges):
    return dict(nodes=nodes, edges={f'{s}_{t}': dict(source=s, target=t, source_port=sp, target_port=tp,
                                                    properties=dict(length=L, refractive_index=1.0))
                                    for s, t, sp, tp, L in edges})


def _mirror(R, loss=5e-6, tuning=0.0):  # differometor stores rho = R / (1 - loss)
    return dict(component='mirror', properties=dict(loss=loss, reflectivity=R / (1 - loss), tuning=tuning))


def test_fabry_perot_buildup_and_shot_noise():
    R1, R2, P = 0.986, 1 - 5e-6 - 1e-3, 10.0
    s = _setup(dict(l0=dict(component='laser', properties=dict(power=P, phase=0.0)),
                    itm=_mirror(R1), etm=_mirror(R2),
                    det=dict(component='detector', properties={}, target='etm', port='right', direction='out'),
                    noise=dict(component='qnoised', properties={}, target='etm', port='right', direction='out'),
                    sig=dict(component='signal', properties=dict(amplitude=1.0, phase=0.0), target='itm_etm')),
               [('l0', 'itm', 'right', 'left', 1.0), ('itm', 'etm', 'right', 'left', 4000.0)])
    m, info = build_model(s, with_power_detectors=True)
    sol = m.run(Noxaxis())
    T1 = 1 - 5e-6 - R1
    circ = P * T1 / (1 - np.sqrt(R1 * R2)) ** 2
    assert sol['pw_' + fname('itm__right__out')] == pytest.approx(circ, rel=1e-9)
    p_out = float(np.real(sol['dc_' + fname('det')]))
    q = float(sol['qn_' + fname('noise')])
    assert q == pytest.approx(np.sqrt(2 * H * NU * p_out), rel=1e-6)  # no RP: masses absent


def test_open_circulator_ports_detected():
    s = _setup(dict(c=dict(component='directional_beamsplitter', properties={}), a=_mirror(0.5), b=_mirror(0.5)),
               [('c', 'a', 'right', 'left', 1.0), ('b', 'c', 'right', 'left', 1.0)])
    assert open_dbs_ports(s) == ['c.top', 'c.bottom']

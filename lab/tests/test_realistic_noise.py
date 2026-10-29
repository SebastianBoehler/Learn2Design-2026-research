import numpy as np
import pytest

from lab.realistic_noise.budget import GROUPS, Budget, beam_feasible
from lab.realistic_noise.run import inj_db
from lab.realistic_noise import analyse


def test_budget_scaling_laws():
    b = Budget()
    f = np.array(b.d["freq"])[::40]
    ref = b.displacement(f, b.m_ref)
    light = b.displacement(f, b.m_ref / 1000)
    assert np.allclose(light["suspension"] / ref["suspension"], 1000 ** 0.5)
    assert np.allclose(light["coating"] / ref["coating"], 10.0)  # 1/w, w ~ m^(1/3)
    assert np.allclose(light["seismic"], ref["seismic"]) and np.allclose(light["newtonian"], ref["newtonian"])
    raw = np.asarray(b.d["displacement_per_test_mass"]["coating"])[::40]
    assert np.allclose(ref["coating"], raw, rtol=1e-9)


def test_beam_feasibility_bounds():
    b = Budget()
    assert beam_feasible(200.0, 4000.0, b)[0]  # Voyager-size optic holds a 4 km beam
    assert not beam_feasible(0.01, 4000.0, b)[0]  # a 10 g optic does not
    assert beam_feasible(0.01, 1.0, b)[0]


def test_injection_loss_equivalent_db():
    assert np.isclose(inj_db(0.0)(10.0), 10.0)
    assert np.isclose(inj_db(0.1)(10.0), -10 * np.log10(0.9 * 0.1 + 0.1))
    assert np.isclose(inj_db(0.1)(0.0), 0.0)


def _synthetic(n_f=8, eta_vac=1.0):
    f = np.logspace(1.3, 3.7, n_f)
    a = {"freqs": f, "names": np.array(["m1", "m2"]), "masses": np.array([200.0, 0.01])}
    for v in ("comp", "loss", "inj", "real"):
        a.update({f"{v}/T": np.full(n_f, 2.0), f"{v}/q": np.full(n_f, 3.0), f"{v}/vac": np.full(n_f, eta_vac),
                  f"{v}/a": np.full(n_f, 1.0), f"{v}/f": np.zeros(n_f), f"{v}/gain": np.ones((2, n_f)) * 1e-4})
    return a


def test_curves_competition_matches_dfbench_formula():
    tot, parts = analyse.curves(_synthetic(), "comp", 1.0, (), Budget())
    assert np.allclose(tot, np.sqrt(3.0 ** 2 + 1.0) / 2.0)
    assert set(parts) == {"quantum", "laser"}


def test_curves_efficiency_and_classical_add_noise():
    b, a = Budget(), _synthetic()
    base, _ = analyse.curves(a, "real", 1.0, (), b)
    eta, _ = analyse.curves(a, "real", 0.9, (), b)
    full, parts = analyse.curves(a, "real", 0.9, GROUPS, b)
    assert np.allclose(eta ** 2 - base ** 2, (1 / 0.9 - 1) * 1.0 / 4.0)
    assert np.all(full >= eta) and set(GROUPS) <= set(parts) and np.all(parts["suspension"] > 0)


@pytest.mark.skipif(True, reason="slow (differometor build); run lab/realistic_noise checks manually")
def test_voyager_reproduces_dfbench_reference():
    from dfbench.problems import UIFOProblem
    from lab.realistic_noise import model as M
    p = UIFOProblem(size=3, topology_seed=98591154)
    e = M.for_voyager(p._frequencies).evaluate(np.zeros(0))
    s = np.sqrt(e["q"] ** 2 + e["a"] ** 2 + e["f"] ** 2) / e["T"]
    assert np.allclose(s, np.asarray(p._target_sensitivities).squeeze(), rtol=1e-8)

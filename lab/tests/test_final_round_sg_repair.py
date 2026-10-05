"""A failed numerical candidate must never reach a physical Objective trial."""
from types import SimpleNamespace
import numpy as np
import pytest
from lab.final_round_sg_repair import geometry


def test_safe_solver_candidate_keeps_all_power_constraints():
    delta, receipt = geometry.solve(np.array([.5]),np.array([.25]),np.array([0]),
        np.array([.9999,.9998]),np.array([[-1.],[0.],[1.]]),.00125)
    assert delta[0] == pytest.approx(.00016)
    assert receipt['constraints'] == 2 and 'reason' not in receipt


@pytest.mark.parametrize('u,delta,derivative,util,field',[
    (0.,5e-10,0.,.5,'chart_indices'),
    (.5,.002,0.,.5,'maximum_step_excess'),
    (.5,.001,1.,1.,'power_row_indices')])
def test_unsafe_candidate_is_recorded_and_rejected(monkeypatch,u,delta,derivative,util,field):
    fitted=SimpleNamespace(status=0,success=True,message='optimal',x=np.array([delta,0.]))
    monkeypatch.setattr(geometry,'linprog',lambda *a,**k:fitted)
    step,receipt=geometry.solve(np.array([u]),np.array([.001]),np.array([0]),
        np.array([util]),np.array([[-1.],[derivative]]),.00125)
    assert step is None
    assert receipt['reason']=='unsafe_lp_candidate_rejected'
    assert receipt['candidate_delta']==[delta]
    assert receipt['violations'][field]


def test_actual_solver_error_still_surfaces(monkeypatch):
    fitted=SimpleNamespace(status=4,success=False,message='numerical failure')
    monkeypatch.setattr(geometry,'linprog',lambda *a,**k:fitted)
    with pytest.raises(RuntimeError,match='numerical failure'):
        geometry.solve(np.array([.5]),np.array([.25]),np.array([0]),
            np.array([.5]),np.array([[-1.],[0.]]),.00125)

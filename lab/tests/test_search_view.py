"""Protect measured cutoff and feasibility semantics in the exported view."""
from lab.search_view.data import curve
import json
import pytest
from lab.search_view import data


def test_curve_excludes_infeasible_and_post_budget_results():
    rows = [dict(seconds=60,losses=[1.,-3.],feasible=[True,False]),
            dict(seconds=120,losses=[.5,None],feasible=[True,True]),
            dict(seconds=14401,losses=[-10.],feasible=[True])]
    assert curve(rows) == [[1.,1.],[2.,.5],[240.,.5]]


def test_curve_preserves_no_feasible_evidence():
    assert curve([dict(seconds=1,losses=[2.],feasible=[False])]) == []


def test_complete_view_rejects_partial_verification(tmp_path, monkeypatch):
    packet = tmp_path / 'verification.json'
    packet.write_text(json.dumps(dict(status='partial', arms=[])))
    monkeypatch.setattr(data, 'PACKET', packet)
    with pytest.raises(ValueError, match='Complete raw validation'):
        data.build()


def test_complete_view_rejects_changed_result(tmp_path, monkeypatch):
    (tmp_path / 'result.json').write_text('{}')
    monkeypatch.setattr(data, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='Verified result hash differs'):
        data.load_arm(dict(directory='.', result_sha256='wrong'))


def test_qn_trails_split_restarts_and_map_accepted_slots():
    import numpy as np
    from lab.search_view.trajectories import reconstruct
    initial = np.array([[s, 0, 1, 2, 1] for s in range(8)], dtype=float)
    groups = [initial, np.array([[10, 0, 2, 1, 1]]), np.array([[30, 0, 3, .5, 1]])]
    events = [dict(event='qn_start', seconds=61),
              dict(event='qn_iteration', seconds=121, accepted=[3]),
              dict(event='qn_restart', seconds=181, replacements=[dict(slot=3)])]
    paths = reconstruct('QN', groups, events)
    third = [p for p in paths if p['slot'] == 3]
    assert len(third) == 2
    assert [p[0] for p in third[0]['points']] == [3, 10]
    assert [p[0] for p in third[1]['points']] == [30]
    events[1]['accepted'] = [3, 4]
    with pytest.raises(ValueError, match='association'):
        reconstruct('QN', groups, events)


def test_basin_replacement_breaks_only_replaced_slot():
    import numpy as np
    from lab.search_view.trajectories import reconstruct
    groups = [np.array([[s, 0, t, 2-t/10, 1] for s in range(16)], dtype=float) for t in (1, 3)]
    paths = reconstruct('BASIN', groups, [dict(event='basin_replacement', seconds=120, replaced=[5])])
    assert len(paths) == 17
    assert [p['recorded_states'] for p in paths if p['slot'] == 5] == [1, 1]
    assert next(p['recorded_states'] for p in paths if p['slot'] == 4) == 2


def test_terrain_does_not_bridge_unvisited_gap():
    import numpy as np
    from lab.search_view.terrain import terrain
    points = [[base+x, y, x+y] for base in (0, 100) for x in (0, .1, .2)
              for y in (0, .1, .2) for _ in range(4)]
    result = terrain(points, cells=20)
    vertices = np.asarray(result['vertices'])
    for triangle in result['triangles']:
        assert np.ptp(vertices[triangle, 0]) < 1
    assert result['input_points'] == len(points)

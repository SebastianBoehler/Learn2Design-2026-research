import gzip
import json

from lab.valley_analysis.logs import analyse


def _row(query, lane, n, phase, loss, feasible, accepted, radius, penalty=0.):
    return dict(query=query, lane=lane, lane_queries=n, phase=phase, scored=True, objective_seconds=float(query),
                evaluator_seconds=.001, optimizer_seconds=.002, compilation_seconds=0., chart_seconds=0.,
                loss=loss + penalty, sensitivity=loss, penalty=penalty, feasible=feasible, accepted=accepted,
                rho=None, radius=radius)


def test_analyse_records_feasibility_and_halving(tmp_path):
    rows, q = [], 0
    # Lane 0 improves every trial; lane 1 is infeasible on alternate trials and never improves.
    for n in range(1, 7):
        q += 1
        rows.append(_row(q, 0, n, "start" if n == 1 else "trial", 5. - n, True, True, .1 * n))
        q += 1
        rows.append(_row(q, 1, n, "start" if n == 1 else "trial", 4., n % 2 == 0, False, .1,
                         penalty=0. if n % 2 == 0 else .5))
    result = dict(optimizer="valley", core=dict(name="difo"), status="success", best=-1.,
                  objective_seconds_at_return=12.,
                  phase_log=[dict(phase="halving", queries_per_lane=3, kept=[0, 1], cut=[])],
                  lanes=[dict(state="active"), dict(state="active")])
    (tmp_path / "result.json").write_text(json.dumps(result))
    with gzip.open(tmp_path / "queries.jsonl.gz", "wt") as handle:
        handle.writelines(json.dumps(r) + "\n" for r in rows)
    out = analyse(tmp_path)
    first = out["per_bin"][0]
    assert out["queries"] == 12
    assert first["lanes"] == 2
    # Lane 0 sets a record on all 5 trials; lane 1 only on its first trial (no earlier trial).
    assert abs(first["improving_mean"] - (1. + .2) / 2) < 1e-12
    assert first["penalty_when_infeasible_q50_90"][0] == .5
    assert out["halvings"][0]["kept"] == 2
    assert out["lanes_feasible_below"]["0"] == 1

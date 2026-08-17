from summarize import performance_conditions


def test_four_wins_negative_median_and_margin_pass():
    conditions = performance_conditions([-0.2, -0.1, -0.08, -0.06, 0.01])
    assert all(conditions.values())


def test_three_wins_do_not_promote():
    conditions = performance_conditions([-2.0, -0.1, -0.1, 0.01, 0.01])
    assert not conditions["candidate_wins_four_of_five"]


def test_mean_margin_is_independently_required():
    conditions = performance_conditions([-0.01, -0.01, -0.01, -0.01, 0.20])
    assert not conditions["paired_mean_margin"]

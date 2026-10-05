"""Freeze paired assignments and validate both policies without scoring."""
import json
import pytest

from lab.fresh_panel.protocol import HERE, ROOT, assignment, require_base
from lab.fresh_panel.preparation import authorized, prior_check
from lab.fresh_panel.validate import validate_case


def test_exact_pairs_and_authorization():
    authorized()
    prior_check()
    bases = json.loads((HERE / 'bases.json').read_text())['cases']
    assert len(bases) == 4
    assert [assignment(i)['method'] for i in range(8)] == ['S', 'H'] * 4
    assert len({row['topology_string'] for row in bases.values()}) == 4
    for lane in range(4):
        control, challenger = assignment(2 * lane), assignment(2 * lane + 1)
        assert {k: control[k] for k in ('topology_seed', 'optimizer_seed', 'proposal_seed')} == {
            k: challenger[k] for k in ('topology_seed', 'optimizer_seed', 'proposal_seed')}
    with pytest.raises(ValueError, match='unregistered'):
        assignment(8)


def test_zero_evaluation_base_and_policy_build(tmp_path):
    import jax
    from lab.parallel_context import prepare
    from lab.cma_population.policy import build as submitted
    from lab.followup_wave.power_redistribution import build as power
    from lab.followup_wave.power_operator import context
    from lab.public_reference.identity import ASSETS

    jax.config.update('jax_enable_x64', True)
    case = assignment(0)
    obj, _, base = prepare(case['topology_seed'], case['optimizer_seed'],
                            case['proposal_seed'], case['seconds'])
    require_base(0, base)
    require_base(1, base)
    assert 'problem_spec' not in base
    validate_case(1, dict(identity=base, corpus=dict(corpus_overlap=False,
        canonical_coverage=True, objective_evaluations=0)))
    assert obj.eval_count == 0
    assert 1 <= len(context(obj)['power']) <= 8
    reference = ASSETS / 'rank4_compatible.py'
    assert submitted(reference, 'S', tmp_path, {}, case['proposal_seed']).module
    assert power(reference, tmp_path, {}, case['proposal_seed']).module
    assert obj.eval_count == 0

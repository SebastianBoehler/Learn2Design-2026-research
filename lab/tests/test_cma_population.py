"""Proposal semantics and scientific/budget gates, without simulator calls."""
import numpy as np
import pytest
from lab.cma_population.population import Population,centers
from lab.cma_population.protocol import assignment,decision,GENERATIONS,ISLANDS,POPULATION


def test_cma_adapts_real_distribution_without_changing_global_rng():
    np.random.seed(173)
    expected=np.random.get_state()
    means=np.full((4,3),2.)
    p=Population(means,'C',172)
    for _ in range(18):
        x=p.ask(0);p.tell(0,x,np.square(x).sum(axis=1))
    assert np.linalg.norm(p.strategies[0].mean)<np.linalg.norm(means[0])*.3
    observed=np.random.get_state()
    assert expected[0]==observed[0] and expected[2:]==observed[2:]
    np.testing.assert_array_equal(expected[1],observed[1])


def test_fixed_proposals_remain_fixed_and_require_exact_ask_points():
    p=Population(np.zeros((4,3)),'U',172)
    x=p.ask(0)
    with pytest.raises(ValueError):p.ask(0)
    with pytest.raises(AssertionError):p.tell(0,x+.01,np.ones(32))
    np.testing.assert_array_equal(p.means,np.zeros((4,3)))


def test_nonfinite_fitness_rejected_instead_of_silent_replacement():
    p=Population(np.zeros((4,3)),'C',172);x=p.ask(0)
    with pytest.raises(ValueError):p.tell(0,x,np.full(32,np.nan))


def test_centers_retain_best_and_distinct_screen_locations():
    c=np.arange(128,dtype=float).reshape(64,2)
    picked=centers(c,np.arange(64.))
    np.testing.assert_array_equal(picked[0],c[0])
    assert len(np.unique(picked,axis=0))==4


def rows(delta=-.03,control=-.005):
    values=[]
    for i in range(6):
        a=assignment(i);m=a['method']
        values.append(dict(assignment=a,method=m,status='success',loss={'N':1.,'U':1.+control,'C':1.+delta}[m],
            identity=dict(base_hash=str(a['topology_seed'])),initial_screen=dict(arrays=dict(candidates=dict(sha256='same'))),
            proposal=dict(generations=GENERATIONS*ISLANDS,evaluations=GENERATIONS*ISLANDS*POPULATION)))
    return values


def test_gate_requires_both_comparators_and_complete_proposal_work():
    assert decision(rows())['run']
    assert not decision(rows(delta=-.005))['run']
    assert not decision(rows(control=-.04))['run']
    bad=rows();bad[-1]['proposal']['generations']-=1
    with pytest.raises(ValueError):decision(bad)
    bad=rows();bad[-1]['initial_screen']['arrays']['candidates']['sha256']='different'
    with pytest.raises(ValueError):decision(bad)


def test_followup_counterbalances_candidate_and_keeps_controls_separate():
    assert [assignment(i)['method'] for i in range(6,10)]==['C','N','S','C']
    assert len({assignment(i)['topology_seed'] for i in range(10)})==4
    # Six single arms, then only two sequential-pair lanes plus nine smoke caps.
    assert 6*(4*60+35)+2*(8*60+35)+9*5<48*60
    with pytest.raises(ValueError):assignment(10)

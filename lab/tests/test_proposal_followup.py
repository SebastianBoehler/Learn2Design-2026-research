"""DE selection, isolation, evidence reconstruction and prospective gates."""
from datetime import timedelta
import numpy as np
import pytest
from lab.proposal_followup.evolution import DifferentialEvolution
from lab.proposal_followup.protocol import assignment,decision,enough_time,DEADLINE,RESERVATION_HOURS


def test_de_deferred_selection_and_distinct_donors():
    before=np.random.get_state();p=DifferentialEvolution(np.full((4,5),2.),'D',19)
    for g in range(64):
        for i in range(4):
            x=p.ask(i);old=None if p.fitness[i] is None else p.fitness[i].copy()
            p.tell(i,x,np.square(x).sum(axis=1))
            if old is not None:assert np.all(p.fitness[i]<=old)
    assert len(p.history)==256
    assert max(float(x.min()) for x in p.fitness)<1
    for record in p.history[4:]:
        assert record['crossover'].any(axis=1).all()
        for i,donors in enumerate(record['donors']):assert i not in donors and len(set(donors))==3
    after=np.random.get_state();np.testing.assert_array_equal(before[1],after[1]);assert before[2:]==after[2:]


def test_de_rejects_mutated_results_and_double_ask():
    p=DifferentialEvolution(np.zeros((4,3)),'D',19);x=p.ask(0)
    with pytest.raises(ValueError):p.ask(0)
    with pytest.raises(ValueError):p.tell(0,x+1,np.ones(32))


def test_cases_seed_separation_and_full_budget_deadline():
    cases=[assignment(i) for i in range(8)]
    assert len({r['topology_seed'] for r in cases})==4
    assert [r['method'] for r in cases]==['N','U','N','D','U','N','D','N']
    for i in range(0,8,2):
        for k in ('topology_seed','optimizer_seed','proposal_seed'):assert cases[i][k]==cases[i+1][k]
    assert enough_time(2,DEADLINE-timedelta(hours=8,minutes=30))
    assert not enough_time(2,DEADLINE-timedelta(hours=8,minutes=29))
    assert RESERVATION_HOURS==4*(4+35/60)+2*(8+35/60)+7*5/60
    assert RESERVATION_HOURS<40


def test_gate_keeps_families_separate_and_checks_pairs():
    rows=[]
    for i in range(4):
        a=assignment(i)
        rows.append(dict(assignment=a,method=a['method'],status='success',loss=[1,.95,1,1.03][i],
            identity=dict(base_hash=str(a['topology_seed'])),initial_screen=dict(arrays=dict(candidates=dict(sha256='same'))),
            proposal=dict(generations=256,evaluations=8192)))
    gate=decision(rows)
    assert gate['families']['U']['run'] and not gate['families']['D']['run']
    rows[1]['initial_screen']['arrays']['candidates']['sha256']='changed'
    with pytest.raises(ValueError):decision(rows)

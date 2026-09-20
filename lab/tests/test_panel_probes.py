"""The concurrent pair shares bases and proposal state, with no pre-score evaluation."""
import pytest
from lab.tests.panel_fixtures import probes


def test_pair_admits_only_identical_zero_evaluation_proposal_state():
    from lab.reset_age.panel_probes import validate_probes
    assert validate_probes(probes(),'a'*64,1000001,'b'*64)['passed']


def test_two_matching_but_wrong_evaluators_are_rejected():
    from lab.reset_age.panel_probes import validate_probes
    from lab.tests.panel_fixtures import resign
    from lab.campaigns.runtime_provenance import canonical_fingerprint
    rows = probes()
    for row in rows:
        r = row['runtime']
        r['evaluator_sources']['dfbench'] = 'f'*64
        r['evaluator_fingerprint'] = canonical_fingerprint(dict(sources=r['evaluator_sources'],
            packages={k:r['packages'][k] for k in ('dfbench','differometor')}))
        resign(r)
    with pytest.raises(ValueError,match='evaluator'):
        validate_probes(rows,'a'*64,1000001,'b'*64)


@pytest.mark.parametrize('field,value', [('objective_evaluations',1),('corpus_overlap',True),
    ('canonical_coverage',False),('source','e'*64),('topology',1000002)])
def test_invalid_probe_denies_the_pair(field,value):
    from lab.reset_age.panel_probes import validate_probes
    rows = probes()
    rows[1][field] = value
    with pytest.raises(ValueError): validate_probes(rows,'a'*64,1000001,'b'*64)


@pytest.mark.parametrize('field,value', [('base_hash','e'*64),('optimizer_seed',93102),
    ('proposal_seed',93202),('population_sha256','f'*64),('fork_fingerprints',['e'*64]*16)])
def test_identity_or_initial_state_drift_denies_the_pair(field,value):
    from lab.reset_age.panel_probes import validate_probes
    rows = probes()
    rows[1]['identity'][field] = value
    with pytest.raises(ValueError): validate_probes(rows,'a'*64,1000001,'b'*64)


@pytest.mark.parametrize('damage',['missing','empty','invalid_hash','truthy_pass','overhead'])
def test_matching_incomplete_initial_or_numerical_evidence_is_rejected(damage):
    from lab.reset_age.panel_probes import validate_probes
    rows = probes()
    for row in rows:
        if damage=='missing': row['identity'].pop('population_sha256')
        if damage=='empty': row['identity']['fork_fingerprints'] = []
        if damage=='invalid_hash': row['identity']['population_sha256'] = 'invalid'
        if damage=='truthy_pass': row['numerical_probe']['passed'] = 'no'
        if damage=='overhead': row['numerical_probe']['seconds_per_update'] = {'True':[.1]*5,'False':[.001]*5}
    with pytest.raises(ValueError): validate_probes(rows,'a'*64,1000001,'b'*64)

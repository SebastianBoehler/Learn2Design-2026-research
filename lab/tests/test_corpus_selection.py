import pytest

from lab.corpus_selection import select_donors


def artifact():
    return {'topologies': [{'bounds': [[0], [1]], 'roles': [['a', 'x']]}],
            'donors': [{'hash': str(i), 'root': str(i), 'topology_id': 0,
                        'bounded_values': [v], 'stored_loss': -1}
                       for i, v in enumerate([0, .1, .5, 1, .8])]}


def test_distinct_roots_and_parameter_separation_are_deterministic():
    result = select_donors(artifact(), [.4], [[0], [1]], [['a', 'x']])
    assert [r['donor_hash'] for r in result] == ['0', '3', '2', '4']
    assert len({r['root'] for r in result}) == 4


def test_related_entries_cannot_fill_missing_root_diversity():
    data = artifact()
    for donor in data['donors']:
        donor['root'] = 'one-family'
    with pytest.raises(ValueError, match='four compatible'):
        select_donors(data, [.4], [[0], [1]], [['a', 'x']])


def test_no_role_overlap_does_not_claim_a_corpus_proposal():
    with pytest.raises(ValueError, match='four compatible'):
        select_donors(artifact(), [.4], [[0], [1]], [['b', 'x']])

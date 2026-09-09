"""Initial-only interventions, literal marginal preservation and prefix-clock gates."""
from types import SimpleNamespace
import numpy as np
import pytest
from lab.donor_structure import protocol
from lab.donor_structure.analysis import paired_gate, validate, validate_artifacts
from lab.donor_structure.prefix import PrefixObjective
from lab.donor_structure.transform import array_hash, instrument, marginal_bits, permute_bank


def test_permutation_preserves_coordinate_bits_and_uses_private_rng():
    bank = np.arange(16*4, dtype=np.float64).reshape(16, 4)
    bank[0, 0] = -0.0
    np.random.seed(123)
    expected_draw = np.random.random()
    np.random.seed(123)
    changed, indices = permute_bank(bank, 103201)
    assert np.random.random() == expected_draw
    assert np.array_equal(marginal_bits(bank), marginal_bits(changed))
    assert np.array_equal(changed, np.take_along_axis(bank, indices, axis=0))
    assert np.array_equal(indices, permute_bank(bank, 103201)[1])
    assert not np.array_equal(changed, bank)
    assert np.signbit(bank[0, 0])


@pytest.mark.parametrize('bank', [np.ones((15, 4)), np.ones((16, 0)), np.full((16, 4), np.nan)])
def test_malformed_initial_banks_fail(bank):
    with pytest.raises(ValueError):
        permute_bank(bank, 103201)


def test_prefix_stops_at25minutes_with_four_hour_schedule_and_forwards_calls():
    objective = SimpleNamespace(time_elapsed=1500., max_time=1500, budget_exceeded=True,
                                eval_count=0, public_call=lambda: 'real objective')
    prefix = PrefixObjective(objective)
    assert prefix.max_time == 14400 and objective.max_time == 1500
    assert prefix.budget_progress_fraction == 1500/14400
    assert prefix.budget_exceeded is True
    assert prefix.public_call() == 'real objective'
    prefix.algorithm_str = 'native'
    assert objective.algorithm_str == 'native' and objective.eval_count == 0


def test_native_optimizer_and_kick_paths_are_inherited_unchanged(tmp_path):
    from lab.public_reference.worker import load
    native, _ = load('rank4')
    altered = instrument(type(native), 'scrambled', 103201, tmp_path)
    assert type(altered).optimize is type(native).optimize
    assert type(altered)._pick_donor is type(native)._pick_donor
    assert type(altered)._load_index is type(native)._load_index
    assert {k: v for k, v in vars(altered).items() if k != 'diagnostic'} == vars(native)


class NativeHookFixture:
    def __init__(self):
        self.phase_log = ['donor dist=1']

    def _build_starts(self, obj, key, ws=None):
        return np.arange(64, dtype=np.float64).reshape(16, 4)

    def _screen_once(self, obj, base, rng, pool, sigmas, collect_fp=False):
        obj.eval_count = pool
        return np.tile(base, (pool//16, 1)), np.ones(pool)

    @staticmethod
    def _chunked_vg_aux(obj, X, chunk_size):
        return 'unchanged gradient call'


def capture(tmp_path, method):
    algo = instrument(NativeHookFixture, method, 103201, tmp_path)
    obj = SimpleNamespace(eval_count=0, time_elapsed=1.)
    bank = algo._build_starts(obj, None)
    screen, _ = algo._screen_once(obj, bank, None, 1024, (.15, .4, .9))
    assert algo._chunked_vg_aux(obj, screen[:16], 8) == 'unchanged gradient call'
    algo._artifact('first-batch', parameters=screen[:8])
    return {'method': method, 'permutation_seed': 103201, 'diagnostic': algo.diagnostic,
            'first_evaluation_sha256': array_hash(screen[:8])}


@pytest.mark.parametrize('method', protocol.METHODS)
def test_artifacts_reconstruct_bank_permutation_and_selected_screen(tmp_path, method):
    row = capture(tmp_path, method)
    assert validate_artifacts(row, tmp_path)['valid']
    with (tmp_path/'bank.npz').open('ab') as stream:
        stream.write(b'corruption')
    with pytest.raises(ValueError, match='hash mismatch'):
        validate_artifacts(row, tmp_path)


def row_fixture():
    identity = {'topology_seed': 377, 'optimizer_seed': 92101, 'proposal_seed': 92201}
    probe = dict(source='s', identity=identity, runtime={'fingerprint': 'r'},
                 objective_evaluations=0, corpus_overlap=False, canonical_coverage=True,
                 schedule_seconds=14400, scored_cap=1500)
    row = dict(status='success', source='s', topology=377, method='intact', identity=identity,
               runtime=probe['runtime'], parent_gate={'gpu_context_absent': True},
               entry_eval_count=0, schedule_seconds=14400, scored_cap=1500,
               permutation_seed=103201, scored_seconds=1500., wall_seconds=1800.,
               phase_log=['donor dist=1'], eval_count=1025,
               diagnostic={'initial_bank_only': True, 'bank': {'marginals_exact': True,
                           'changed_entries': 12}, 'screen': {'entry_eval_count': 0, 'exit_eval_count': 1024}},
               trace=[{'seconds': 180., 'losses': [1.]*1024, 'feasible': [True]*1024},
                      {'seconds': 1499., 'losses': [.3], 'feasible': [True]}])
    return row, probe


def test_attainment_is_censored_and_screen_feasibility_separated():
    row, probe = row_fixture()
    result = validate(row, probe, 's')
    assert result['loss'] == .3 and result['first_feasible_seconds'] == 180.
    assert result['attainment_seconds'] == {'0.2': None, '0.5': 1499., '1.0': 180., '2.0': 180.}
    assert result['screen_finite_feasible_fraction'] == 1.
    row['trace'][0]['feasible'] = [False]*1024
    row['trace'][1]['feasible'] = [False]
    result = validate(row, probe, 's')
    assert result['loss'] is None and result['first_feasible_seconds'] is None


@pytest.mark.parametrize('field,value', [('eval_count', 1024), ('scored_seconds', 800),
    ('schedule_seconds', 1500), ('entry_eval_count', 1), ('permutation_seed', 92101)])
def test_invalid_science_contract_is_rejected(field, value):
    row, probe = row_fixture()
    row[field] = value
    with pytest.raises(ValueError):
        validate(row, probe, 's')


@pytest.mark.parametrize('seconds', [float('nan'), -1., 1600.])
def test_invalid_clock_rejected(seconds):
    row, probe = row_fixture()
    row['trace'][1]['seconds'] = seconds
    with pytest.raises(ValueError):
        validate(row, probe, 's')


def test_short_prefix_cannot_run_halfway_survivor_selection():
    row, probe = row_fixture()
    row['phase_log'].append('select@0.50')
    with pytest.raises(ValueError):
        validate(row, probe, 's')


def test_paired_gate_needs_both_finite_harms_and_original_bank_identity():
    rows, originals = [], []
    for topology in protocol.TOPOLOGIES:
        for method, loss in [('intact', .3), ('scrambled', .34)]:
            rows.append({'topology': topology, 'method': method, 'loss': loss, 'mechanism_exercised': True})
            originals.append({'topology': topology, 'method': method, 'identity': topology, 'runtime': 'r',
                'diagnostic': {'bank': {'before_sha256': 'same', 'scrambled_sha256': 'same-shuffle'}}})
    assert paired_gate(rows, originals)['joint_structure_gate_pass']
    rows[1]['loss'] = None
    assert not paired_gate(rows, originals)['joint_structure_gate_pass']
    rows[1]['loss'] = .29
    assert not paired_gate(rows, originals)['joint_structure_gate_pass']
    originals[1]['diagnostic']['bank']['before_sha256'] = 'different'
    with pytest.raises(ValueError):
        paired_gate(rows, originals)

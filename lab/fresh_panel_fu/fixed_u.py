"""Contemporary exact U policy and local proposal/handoff reconstruction."""
import numpy as np
from lab.cma_population.policy import build as fixed_build
from lab.cma_population.population import centers
from .state_io import load_record

FORK = 'b142e6dfd1e38d777ea13b9f679d520613f0c7b55b3428ca671b3e76096008b6'


def build(path, directory, row, seed):
    algorithm = fixed_build(path, 'U', directory, row, seed)
    row['method_mechanism'] = dict(method='FIXED_U', proposal_generations=256,
        proposal_evaluations=8192, initializer='maxmin16_of_best64_handoff')
    return algorithm


def verify(row, directory, pilot=False):
    del pilot
    if row['algorithm_source']['fork_sha256'] != FORK:
        raise ValueError('fixed proposal control fork differs')
    if row['method_mechanism'] != dict(method='FIXED_U', proposal_generations=256,
            proposal_evaluations=8192, initializer='maxmin16_of_best64_handoff'):
        raise ValueError('fixed proposal definition differs')
    proposal = row['proposal']
    if proposal['generations'] != 256 or proposal['evaluations'] != 8192:
        raise ValueError('fixed proposal acquisition incomplete')
    initial = load_record(directory, row['initial_screen'])
    population = load_record(directory, row['proposal_arrays'])
    handoff = load_record(directory, row['handoff_pool'])
    starts = load_record(directory, row['selected_starts'])
    if (initial['candidates'].shape[0] != 1024 or
            population['candidates'].shape[:2] != (256, 32) or
            starts['candidates'].shape[0] != 16):
        raise ValueError('fixed proposal array shape differs')
    expected_events = np.asarray([(g, island) for g in range(64) for island in range(4)])
    np.testing.assert_array_equal(population['events'][:, :2], expected_events)
    np.testing.assert_array_equal(population['centers'], centers(initial['candidates'], initial['merits']))
    joint = {name: np.concatenate([initial[name], population[name].reshape((-1, *initial[name].shape[1:]))])
             for name in ('candidates', 'merits', 'fingerprints')}
    keep = np.argsort(joint['merits'], kind='stable')[:1024]
    for name in joint:
        np.testing.assert_array_equal(handoff[name], joint[name][keep])
    bounds = np.asarray(row['public_bounds'])
    if bounds.shape != (2, handoff['candidates'].shape[1]) or np.any(bounds[1] <= bounds[0]):
        raise ValueError('fixed proposal public bounds differ')
    cand = np.argsort(handoff['merits'])[:64]
    normalized = (handoff['candidates'][cand] - bounds[0]) / (bounds[1] - bounds[0])
    chosen = [0]
    distance = np.linalg.norm(normalized - normalized[0], axis=1)
    while len(chosen) < 16:
        j = int(np.argmax(distance))
        chosen.append(j)
        distance = np.minimum(distance, np.linalg.norm(normalized - normalized[j], axis=1))
    selected = cand[chosen]
    np.testing.assert_array_equal(starts['candidates'], handoff['candidates'][selected])
    return dict(valid=True, proposal_evaluations=8192, selected_starts=16)

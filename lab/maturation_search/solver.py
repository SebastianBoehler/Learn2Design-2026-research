"""Fixed maturation and lottery protection of post-birth trial lineages."""
import numpy as np
from . import state as ms


def birth(current, archive, candidates, merits, used, rng, seconds):
    before, before_archive = ms.copy(current), ms.copy(archive)
    used_before = used.copy()
    selected = ms.ranked(archive, np.arange(8, 16))[:4]
    ms.assign(current, before_archive, ms.PARENTS, selected)
    ms.assign(archive, before_archive, ms.PARENTS, selected)
    protected = np.sort(rng.choice(4, size=2, replace=False))
    proposals, displacements, screens, origins = [], [], [], []
    for pair, slot in enumerate(ms.TRIALS):
        if pair < 2:
            point, displacement = ms.mutation(current['x'][8 + pair], rng)
            screen, origin = -1, int(current['lineage'][8 + pair])
        else:
            screen = ms.next_screen(candidates, merits, used)
            point, displacement, origin = candidates[screen], np.zeros(current['x'].shape[1]), -1
        ms.newborn(current, slot, point, 16 + pair, origin, seconds)
        proposals.append(point.copy()); displacements.append(displacement)
        screens.append(screen); origins.append(origin)
    ms.assign(archive, current, ms.TRIALS)
    pair_best = ms.copy(current)
    ms.clear_scores(pair_best, np.arange(16))  # Both parent and trial require post-birth observations.
    arrays = ms.snapshot(before=before, after=current, before_archive=before_archive,
                         archive=archive, pair_best=pair_best)
    arrays.update(selected=selected, protected=protected, proposals=np.asarray(proposals),
        displacements=np.asarray(displacements), screen_indices=np.asarray(screens),
        parent_lineages=np.asarray(origins), used_before=used_before, used_after=used.copy())
    return pair_best, protected, arrays


def admit(current, archive, pair_best, protected, candidates, merits, used, rng, seconds):
    before, before_archive, before_pairs = ms.copy(current), ms.copy(archive), ms.copy(pair_best)
    used_before = used.copy()
    parents = {k: v[ms.PARENTS] for k, v in pair_best.items()}
    trials = {k: v[ms.TRIALS] for k, v in pair_best.items()}
    trial_wins = ms.better(trials, parents)
    eligible = np.setdiff1d(np.arange(4), protected)
    winners = np.where(trial_wins[eligible], ms.TRIALS[eligible], ms.PARENTS[eligible])
    if not pair_best['valid'][winners].all():
        raise ValueError('no finite post-birth MATURE winner')
    ms.assign(current, before_pairs, ms.PARENTS[eligible], winners)
    ms.assign(archive, before_pairs, ms.PARENTS[eligible], winners)
    proposals, displacements, screens, origins = [], [], [], []
    for ordinal, pair in enumerate(eligible):
        slot = int(ms.TRIALS[pair])
        if pair < 2:
            point, displacement = ms.mutation(current['x'][8 + pair], rng)
            screen, origin = -1, int(current['lineage'][8 + pair])
        else:
            screen = ms.next_screen(candidates, merits, used)
            point, displacement, origin = candidates[screen], np.zeros(current['x'].shape[1]), -1
        ms.newborn(current, slot, point, 20 + ordinal, origin, seconds)
        proposals.append(point.copy()); displacements.append(displacement)
        screens.append(screen); origins.append(origin)
    ms.assign(archive, current, ms.TRIALS[eligible])
    changed = np.concatenate([ms.PARENTS[eligible], ms.TRIALS[eligible]])
    ms.assign(pair_best, current, changed)
    ms.clear_scores(pair_best, changed)
    if len(np.unique(current['lineage'])) != 16:
        raise ValueError('MATURE duplicated a live lineage')
    unchanged = np.concatenate([ms.ANCHORS, ms.PARENTS[protected], ms.TRIALS[protected]])
    for key in ms.FIELDS:
        np.testing.assert_array_equal(before[key][unchanged], current[key][unchanged])
    arrays = ms.snapshot(before=before, after=current, before_archive=before_archive,
        archive=archive, before_pairs=before_pairs, pair_best=pair_best)
    arrays.update(protected=protected.copy(), eligible=eligible, winners=winners,
        trial_wins=trial_wins, proposals=np.asarray(proposals), displacements=np.asarray(displacements),
        screen_indices=np.asarray(screens), parent_lineages=np.asarray(origins),
        used_before=used_before, used_after=used.copy())
    return arrays


def run(evaluator, starts, candidates, merits, rng):
    started = float(evaluator.elapsed)
    current = ms.state(starts, started)
    candidates, merits = np.asarray(candidates, float), np.asarray(merits, float)
    used = ms.initial_usage(current['x'], candidates, merits)
    archive, pair_best = ms.copy(current), ms.copy(current)
    protected = np.empty(0, dtype=int)
    waves = phase = 0
    birth_seconds = second_due = None
    evaluator.record('mature_start', local_started_seconds=started, birth_due=started + 3600.,
        initial=evaluator.retain('mature-initial', ms.snapshot(current=current)))
    try:
        while not evaluator.exhausted:
            result = evaluator.evaluate(current['x'].copy(), gradients=True)
            seconds = float(evaluator.elapsed)
            ms.observe(current, result)
            ms.improve(archive, current)
            if phase:
                ms.improve(pair_best, current)
            waves += 1
            ms.update(current, result.grad, seconds, rng)
            evaluator.record('mature_step', wave=waves, update_seconds=seconds)
            if phase == 0 and started + 3600. <= seconds < 14400.:
                birth_seconds = seconds
                second_due = max(started + 7200., birth_seconds + 3600.)
                pair_best, protected, arrays = birth(current, archive, candidates, merits, used, rng, seconds)
                phase = 1
                evaluator.record('mature_birth', wave=waves, update_seconds=seconds, second_due=second_due,
                    retained=evaluator.retain('mature-birth', arrays))
            elif phase == 1 and second_due <= seconds < 14400.:
                arrays = admit(current, archive, pair_best, protected, candidates, merits, used, rng, seconds)
                phase = 2
                evaluator.record('mature_admission', wave=waves, update_seconds=seconds,
                    minimum_lifetime=seconds-birth_seconds,
                    retained=evaluator.retain('mature-admission', arrays))
    finally:
        evaluator.record('mature_finish', waves=waves, phase=phase, birth_seconds=birth_seconds,
            second_due=second_due, retained=evaluator.retain('mature-final', dict(
                **ms.snapshot(current=current, archive=archive, pair_best=pair_best),
                protected=protected, used=used)))


def validate(directory, row):
    from .replay import validate as replay
    return replay(directory, row)

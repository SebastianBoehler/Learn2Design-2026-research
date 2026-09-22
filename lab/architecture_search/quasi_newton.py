"""Independent logit-space L-BFGS chains with public, logged evaluations."""
import numpy as np


MEMORY = 8
CHAINS = 8
MAX_DIRECTION = 0.5
ARMIJO = 1e-4
HALVINGS = 8
FAILURES_BEFORE_RESTART = 3


def update_history(history, displacement, gradient_change, memory=MEMORY):
    """Append admissible exact-gradient curvature; clear history on rejection."""
    s = np.asarray(displacement, dtype=np.float64)
    y = np.asarray(gradient_change, dtype=np.float64)
    sy = float(np.dot(s, y))
    scale = float(np.linalg.norm(s) * np.linalg.norm(y))
    valid = (np.all(np.isfinite(s)) and np.all(np.isfinite(y))
             and np.isfinite(sy) and np.isfinite(scale)
             and sy > 1e-10 * scale)
    if not valid:
        history.clear()
        return False
    history.append((s.copy(), y.copy()))
    del history[:-memory]
    return True


def lbfgs_direction(gradient, history, max_direction=MAX_DIRECTION):
    """Return (capped descent direction, reset_required) using two-loop recursion."""
    g = np.asarray(gradient, dtype=np.float64)
    if not np.all(np.isfinite(g)):
        raise ValueError('direction requires a finite gradient')
    q = g.copy()
    alphas = []
    valid = True
    for s, y in reversed(history):
        sy = float(np.dot(s, y))
        if not np.isfinite(sy) or sy <= 1e-10 * np.linalg.norm(s) * np.linalg.norm(y):
            valid = False
            break
        alpha = float(np.dot(s, q)) / sy
        alphas.append(alpha)
        q -= alpha * y
    if valid and history:
        s, y = history[-1]
        q *= float(np.dot(s, y)) / float(np.dot(y, y))
        for (s, y), alpha in zip(history, reversed(alphas)):
            beta = float(np.dot(y, q)) / float(np.dot(s, y))
            q += s * (alpha - beta)
    direction = -q
    reset = not valid or not np.all(np.isfinite(direction))
    reset = reset or (np.any(g != 0) and float(np.dot(g, direction)) >= 0)
    if reset:
        direction = -g.copy()
    largest = float(np.max(np.abs(direction)))
    if largest > max_direction:
        direction *= max_direction / largest
    return direction, reset


def run(evaluator, starts, candidates, merits, rng):
    """Run eight independent chains until the evaluator's common budget ends.

    Starts are the unchanged native sixteen selected logit vectors. Every trial
    and accepted-state gradient is evaluated through the supplied logged adapter.
    ``rng`` is deliberately unused: this policy's restarts are deterministic.
    """
    starts = np.asarray(starts, dtype=np.float64)
    candidates = np.asarray(candidates, dtype=np.float64)
    merits = np.asarray(merits, dtype=np.float64)
    if starts.ndim != 2 or starts.shape[0] != 16:
        raise ValueError('expected native sixteen starts')
    if candidates.shape != (1024, starts.shape[1]) or merits.shape != (1024,):
        raise ValueError('expected complete native screening pool')
    if not np.all(np.isfinite(starts)) or not np.all(np.isfinite(candidates)):
        raise ValueError('nonfinite initial coordinates')
    if np.any(np.isnan(merits)):
        raise ValueError('NaN initial merits')
    x = starts[:CHAINS].copy()
    order = np.argsort(merits, kind='stable')
    used = np.zeros(len(candidates), dtype=np.int64)
    for point in x:
        matches = np.flatnonzero(np.all(candidates == point, axis=1))
        if len(matches):
            used[matches[0]] += 1
    histories = [[] for _ in range(CHAINS)]
    failures = np.zeros(CHAINS, dtype=np.int64)
    if evaluator.exhausted:
        return
    state = evaluator.evaluate(x, gradients=True)
    loss = np.asarray(state.loss, dtype=np.float64).copy()
    grad = np.asarray(state.grad, dtype=np.float64).copy()
    evaluator.record('qn_start', chains=CHAINS, memory=MEMORY,
                     selected_start_indices=list(range(CHAINS)))
    iteration = 0
    while not evaluator.exhausted:
        iteration += 1
        direction = np.zeros_like(x)
        valid = np.isfinite(loss) & np.all(np.isfinite(grad), axis=1)
        for slot in np.flatnonzero(valid):
            direction[slot], reset = lbfgs_direction(grad[slot], histories[slot])
            if reset:
                histories[slot].clear()
                evaluator.record('qn_direction_reset', slot=int(slot), iteration=iteration)
        active = valid & np.any(direction != 0, axis=1)
        accepted = np.zeros(CHAINS, dtype=bool)
        next_x = x.copy()
        accepted_alpha = np.zeros(CHAINS)
        slope = np.einsum('ij,ij->i', grad, direction)
        trial_count = 0
        for halving in range(HALVINGS):
            slots = np.flatnonzero(active & ~accepted)
            if not len(slots) or evaluator.exhausted:
                break
            alpha = 2.0 ** -halving
            trial = x[slots] + alpha * direction[slots]
            evaluated = evaluator.evaluate(trial, gradients=False)
            trial_loss = np.asarray(evaluated.loss)
            ok = np.isfinite(trial_loss) & (trial_loss <= loss[slots] + ARMIJO * alpha * slope[slots])
            chosen = slots[ok]
            next_x[chosen] = trial[ok]
            accepted[chosen] = True
            accepted_alpha[chosen] = alpha
            trial_count += len(slots)
        if evaluator.exhausted:
            return
        changed = np.flatnonzero(accepted)
        curvature_admitted = []
        if len(changed):
            evaluated = evaluator.evaluate(next_x[changed], gradients=True)
            new_loss = np.asarray(evaluated.loss, dtype=np.float64)
            new_grad = np.asarray(evaluated.grad, dtype=np.float64)
            for row, slot in enumerate(changed):
                admitted = update_history(histories[slot], next_x[slot] - x[slot],
                                          new_grad[row] - grad[slot])
                if admitted:
                    curvature_admitted.append(int(slot))
            x[changed] = next_x[changed]
            loss[changed] = new_loss
            grad[changed] = new_grad
            failures[changed] = 0
        failed = np.flatnonzero(~accepted)
        failures[failed] += 1
        for slot in failed:
            histories[slot].clear()
        evaluator.record('qn_iteration', iteration=iteration, trials=trial_count,
                         accepted=changed.tolist(), alpha=accepted_alpha.tolist(),
                         curvature_admitted=curvature_admitted,
                         failed=failed.tolist(), failures=failures.tolist())
        replacement_slots = np.flatnonzero(failures >= FAILURES_BEFORE_RESTART)
        if len(replacement_slots) and not evaluator.exhausted:
            provenance = []
            for slot in replacement_slots:
                index = int(order[np.argmin(used[order])])
                used[index] += 1
                x[slot] = candidates[index]
                histories[slot].clear()
                failures[slot] = 0
                provenance.append(dict(slot=int(slot), candidate_index=index,
                                       candidate_use_count=int(used[index])))
            evaluated = evaluator.evaluate(x[replacement_slots], gradients=True)
            loss[replacement_slots] = np.asarray(evaluated.loss)
            grad[replacement_slots] = np.asarray(evaluated.grad)
            evaluator.record('qn_restart', iteration=iteration, replacements=provenance)

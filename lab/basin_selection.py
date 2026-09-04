"""Frozen ordering for the planned four-chain basin screen."""
import math


def select_chain(summaries):
    if len(summaries) != 4:
        raise ValueError('basin screen requires four chain summaries')
    candidates = []
    for index, row in enumerate(summaries):
        feasible = row['best_feasible_loss']
        finite = row['best_finite_loss']
        if feasible is not None and not math.isfinite(feasible):
            raise ValueError('feasible best must be finite or absent')
        if finite is not None and not math.isfinite(finite):
            raise ValueError('finite best must be finite or absent')
        if feasible is not None and (finite is None or finite > feasible):
            raise ValueError('finite best is inconsistent with feasible best')
        if finite is not None:
            candidates.append((feasible is None, feasible if feasible is not None else finite, index))
    if not candidates:
        raise ValueError('no finite chain evaluation; cannot continue')
    no_feasible, _, selected = min(candidates)
    return selected, {'selection_basis': 'finite_loss' if no_feasible else 'feasible_loss',
                      'selected_chain': selected, 'all_screened_chains_infeasible': no_feasible}

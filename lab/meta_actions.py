"""Prospective paired action starts and geometry from one saved fork."""
import numpy as np
from lab.active_trajectory.role_prior import apply_confident_role_prior_rescue, array_hash


def gradient_update_cosine(gradient, update):
    """Raw positive cosine is ascent-like; zero-norm geometry is unavailable."""
    gradient, update = np.asarray(gradient, dtype=np.float64), np.asarray(update, dtype=np.float64)
    if gradient.ndim != 1 or gradient.shape != update.shape or not gradient.size:
        raise ValueError('gradient and update must be matching nonempty vectors')
    if not np.isfinite(gradient).all() or not np.isfinite(update).all():
        raise ValueError('nonfinite fork geometry')
    scales = np.max(np.abs(gradient)), np.max(np.abs(update))
    if 0 in scales:
        return None
    g, u = gradient / scales[0], update / scales[1]
    return float(np.clip(np.dot(g / np.linalg.norm(g), u / np.linalg.norm(u)), -1., 1.))


def prepare_action_starts(objective, current, archive, artifact):
    """Build both parameter actions; callers reset Adam separately for each tail."""
    current, archive = np.asarray(current, dtype=np.float64), np.asarray(archive, dtype=np.float64)
    if current.ndim != 1 or current.shape != archive.shape or not current.size:
        raise ValueError('fork current and archive must be matching nonempty vectors')
    if not np.isfinite(current).all() or not np.isfinite(archive).all():
        raise ValueError('nonfinite fork parameters')
    rescue, replay = apply_confident_role_prior_rescue(objective, current, artifact)
    changed = int(np.count_nonzero(rescue != current))
    if changed != replay['updated_count'] or changed > replay['authorized_count']:
        raise ValueError('inconsistent rescue change counts')
    starts = {'archive-reset': archive.copy(), 'role-prior-rescue': rescue.copy()}
    return starts, {'source_current_params_hash': array_hash(current),
        'inherited_archive_params_hash': array_hash(archive),
        'action_start_hashes': {name: array_hash(value) for name, value in starts.items()},
        'rescue_available': replay['authorized_count'] > 0, 'rescue_replay': replay,
        'required_optimizer_state': 'reset-for-each-action'}

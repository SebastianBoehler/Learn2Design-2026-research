"""A child inherits its destination's positional clock, never its parent's memory."""
import numpy as np


def install_child(x, m, v, best_x, best_merit, ages, child, slot, due):
    """Return independent buffers; preserve every non-destination byte and archive."""
    target, parent = int(slot), int(child['parent']['slot'])
    due = np.asarray(due, dtype=int)
    values = [np.asarray(a).copy() for a in (x, m, v, best_x, best_merit, ages)]
    xx, mm, vv, bx, bm, aa = values
    point = np.asarray(child['x'], dtype=xx.dtype)
    loss = float(child['loss'])
    if (target not in due or parent in due or target // 8 != parent // 8
            or xx.shape[0] != 16 or point.shape != xx.shape[1:]
            or not np.isfinite(point).all() or not np.isfinite(loss)):
        raise ValueError('child is not eligible for this native replacement')
    xx[target], mm[target], vv[target], aa[target] = point, 0., 0., 0
    if loss < bm[target]:
        bx[target], bm[target] = point, loss
    return dict(x=xx, m=mm, v=vv, best_x=bx, best_merit=bm, age=aa)


def correction_exponents(ages, step):
    """Bias correction at the next update: reset age for even, global for odd."""
    return np.where(np.arange(16) % 2 == 0, np.asarray(ages) + 1, step + 1)

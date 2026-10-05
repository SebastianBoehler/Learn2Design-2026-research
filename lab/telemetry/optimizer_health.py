"""Summaries of measured optimizer arrays; no Objective calls or inferred steps."""
import numpy as np


def _norms(value):
    norms = np.linalg.norm(value, axis=1)
    finite = norms[np.isfinite(norms)]
    return dict(finite_rows=int(len(finite)),
                median=None if not len(finite) else float(np.median(finite)),
                maximum=None if not len(finite) else float(finite.max()))


def summarize(*, before, after, gradient, coordinates, moments=None, ages=None,
              bounds=None, clip_norm=None):
    """Use evaluated inputs and their actual next positions in one coordinate system.

    bounds, when supplied, are exact bounds in that system. clip_norm is the
    algorithm's configured threshold; the count describes raw gradients above
    it, not whether a projected/masked gradient was actually clipped.
    """
    x, y, g = [np.asarray(value, dtype=float) for value in (before, after, gradient)]
    if x.ndim != 2 or not x.size or x.shape != y.shape or x.shape != g.shape:
        raise ValueError('health requires matching nonempty population arrays')
    if not isinstance(coordinates, str) or not coordinates:
        raise ValueError('explicit coordinate system required')
    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('positions must be finite')
    step = y-x
    row = dict(coordinates=coordinates, population=len(x), dimensions=x.shape[1],
        gradient_nonfinite_coordinates=int((~np.isfinite(g)).sum()),
        gradient_l2=_norms(g), actual_step_l2=_norms(step),
        unchanged_rows=int(np.all(step == 0, axis=1).sum()),
        population_rms_spread=float(np.sqrt(np.mean((x-x.mean(axis=0))**2))))
    if moments is not None:
        if set(moments) != {'m', 'v'}:
            raise ValueError('both Adam moments required')
        for name, value in moments.items():
            a = np.asarray(value, dtype=float)
            if a.shape != x.shape or not np.isfinite(a).all():
                raise ValueError('moment shape or finiteness differs')
            row[name+'_l2'] = _norms(a)
    if ages is not None:
        a = np.asarray(ages)
        if a.shape != (len(x),) or a.dtype.kind not in 'iu' or np.any(a < 0):
            raise ValueError('nonnegative integer age per trajectory required')
        row['age'] = dict(minimum=int(a.min()), maximum=int(a.max()))
    if bounds is not None:
        b = np.asarray(bounds, dtype=float)
        if b.shape != (2, x.shape[1]) or not np.isfinite(b).all() or np.any(b[0] >= b[1]):
            raise ValueError('coordinate bounds differ')
        if np.any(x < b[0]) or np.any(x > b[1]) or np.any(y < b[0]) or np.any(y > b[1]):
            raise ValueError('positions outside declared bounds')
        row['exact_boundary_fraction'] = float(np.mean((x == b[0]) | (x == b[1])))
    if clip_norm is not None:
        if not np.isfinite(clip_norm) or clip_norm <= 0:
            raise ValueError('positive clipping threshold required')
        row['raw_gradient_rows_above_clip_norm'] = int((np.linalg.norm(g, axis=1) > clip_norm).sum())
    return row

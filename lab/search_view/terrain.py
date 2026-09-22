"""Local, retrospective terrain approximation in projected coordinates."""
import numpy as np
from scipy.spatial import Delaunay


def terrain(points, cells=160):
    """Pool feasible losses within small cells; never bridge large empty gaps."""
    points = np.asarray(points)
    if points.ndim != 2 or points.shape[1] != 3 or not np.isfinite(points).all():
        raise ValueError('Terrain needs finite projected x/y/loss')
    low = points[:, :2].min(axis=0)
    span = np.ptp(points[:, :2], axis=0)
    if np.any(span == 0):
        raise ValueError('Degenerate terrain projection')
    cell = np.minimum(((points[:, :2]-low)/span*cells).astype(int), cells-1)
    ids = cell[:, 0]*cells+cell[:, 1]
    order = np.argsort(ids, kind='stable')
    groups = np.split(order, np.flatnonzero(np.diff(ids[order]))+1)
    vertices, counts, spreads = [], [], []
    for group in groups:
        if len(group) < 4:
            continue
        rows = points[group]
        vertices.append(np.median(rows, axis=0))
        counts.append(len(group))
        spreads.append(float(np.ptp(rows[:, 2])))
    vertices = np.asarray(vertices)
    if len(vertices) < 4:
        raise ValueError('Insufficient supported terrain cells')
    normalized = (vertices[:, :2]-low)/span*cells
    triangles = Delaunay(normalized).simplices
    edges = normalized[triangles]-np.roll(normalized[triangles], 1, axis=1)
    triangles = triangles[np.linalg.norm(edges, axis=2).max(axis=1) <= 4]
    return dict(vertices=vertices.tolist(), triangles=triangles.tolist(), counts=counts,
                loss_spread=spreads, input_points=len(points), cells=cells,
                label='Interpolated cell medians of all finite feasible post-screen evaluations; full-run retrospective context. Large unsupported gaps are empty. Projection merges different high-dimensional designs.')

"""Fixed-shrinkage donor geometry with an equal-amplitude orientation control."""
import numpy as np


def geometry(donors):
    values = np.asarray(donors, dtype=np.float64)
    if values.ndim != 2 or values.shape[0] != 16 or not values.shape[1]:
        raise ValueError('expected sixteen donor vectors')
    if not np.isfinite(values).all():
        raise ValueError('nonfinite donors')
    scale = values.std(axis=0, ddof=1)
    varying = scale > 1e-12
    standardized = np.zeros_like(values)
    standardized[:, varying] = (values[:, varying] - values[:, varying].mean(axis=0)) / scale[varying]
    correlation = standardized.T @ standardized / 15 + np.diag(~varying)
    covariance = .5 * np.eye(values.shape[1]) + .5 * correlation
    factor = np.linalg.cholesky(covariance)
    if not np.isfinite(factor).all():
        raise ValueError('nonfinite covariance factor')
    return covariance, factor


class ScreenNoise:
    def __init__(self, generator, donors, method):
        if method not in ('C', 'Q'):
            raise ValueError('unregistered correlated proposal')
        self.generator = generator
        self.method = method
        self.donors = np.asarray(donors).copy()
        self.covariance, self.factor = geometry(donors)
        self.parents = []
        self.original = []
        self.transformed = []

    def integers(self, *args, **kwargs):
        parents = self.generator.integers(*args, **kwargs)
        self.parents.append(parents.copy())
        return parents

    def standard_normal(self, shape):
        original = self.generator.standard_normal(shape)
        transformed = original @ self.factor.T
        if self.method == 'Q':
            transformed *= np.where(np.arange(shape[1]) % 2, 1., -1.)
        self.original.append(original.copy())
        self.transformed.append(transformed.copy())
        return transformed

    def arrays(self):
        if len(self.parents) != 3 or len(self.original) != 3:
            raise ValueError('screen noise call count differs')
        return dict(donors=self.donors, covariance=self.covariance, factor=self.factor,
                    parents=np.concatenate(self.parents), original=np.concatenate(self.original),
                    transformed=np.concatenate(self.transformed))

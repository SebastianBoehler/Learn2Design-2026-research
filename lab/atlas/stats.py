"""Small statistics for atlas views: cluster bootstrap over topologies, Spearman rank correlation, compact formats.
Effect sizes with 95 % bootstrap intervals; no pass/fail thresholds."""
import numpy as np

B = 2000


def boot_mean(values, seed=0, b=B):
    """Mean of per-topology values with a percentile bootstrap 95 % CI (resampling topologies)."""
    v = np.asarray([x for x in values if x is not None and np.isfinite(x)], float)
    if len(v) == 0:
        return dict(n=0, mean=None, lo=None, hi=None)
    if len(v) == 1:
        return dict(n=1, mean=float(v[0]), lo=None, hi=None)
    rng = np.random.default_rng(seed)
    m = v[rng.integers(0, len(v), (b, len(v)))].mean(1)
    return dict(n=len(v), mean=float(v.mean()), lo=float(np.percentile(m, 2.5)), hi=float(np.percentile(m, 97.5)))


def boot_median(values, seed=0, b=B):
    v = np.asarray([x for x in values if x is not None and np.isfinite(x)], float)
    if len(v) < 2:
        return dict(n=len(v), median=float(v[0]) if len(v) else None, lo=None, hi=None)
    rng = np.random.default_rng(seed)
    m = np.median(v[rng.integers(0, len(v), (b, len(v)))], 1)
    return dict(n=len(v), median=float(np.median(v)), lo=float(np.percentile(m, 2.5)),
                hi=float(np.percentile(m, 97.5)))


def ranks(v):
    v = np.asarray(v, float)
    o = np.argsort(v, kind="mergesort")
    r = np.empty(len(v))
    r[o] = np.arange(len(v))
    for x in np.unique(v):  # average ties
        k = v == x
        r[k] = r[k].mean()
    return r


def spearman(x, y, seed=0, b=B):
    """Spearman rho with a bootstrap 95 % CI over the paired units (topologies)."""
    p = [(a, c) for a, c in zip(x, y) if a is not None and c is not None and np.isfinite(a) and np.isfinite(c)]
    if len(p) < 4:
        return dict(n=len(p), rho=None, lo=None, hi=None)
    a, c = np.asarray(p).T

    def rho(i):
        ra, rc = ranks(a[i]), ranks(c[i])
        if ra.std() == 0 or rc.std() == 0:
            return np.nan
        return float(np.corrcoef(ra, rc)[0, 1])
    idx = np.arange(len(a))
    rng = np.random.default_rng(seed)
    bs = np.array([rho(rng.integers(0, len(a), len(a))) for _ in range(b)])
    bs = bs[np.isfinite(bs)]
    return dict(n=len(a), rho=rho(idx), lo=float(np.percentile(bs, 2.5)) if len(bs) else None,
                hi=float(np.percentile(bs, 97.5)) if len(bs) else None)


def ci(d, key="mean", fmt="{:+.3f}"):
    if d.get(key) is None:
        return "n/a"
    s = fmt.format(d[key])
    if d.get("lo") is not None:
        s += f" [{fmt.format(d['lo'])}, {fmt.format(d['hi'])}]"
    return s + f" (n={d['n']})"

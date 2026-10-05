"""Durable source-bound event state, including controller clocks and RNG."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

import numpy as np


def key_record(key):
    if isinstance(key, tuple):
        return dict(type='tuple', items=[key_record(v) for v in key])
    if isinstance(key, np.generic):
        return dict(type='numpy_scalar', dtype=str(key.dtype), value=safe(key.item()))
    if key is None or isinstance(key, (str, int, float, bool)):
        return dict(type=type(key).__name__, value=safe(key))
    raise TypeError('SG cannot retain dictionary key type '+type(key).__name__)


def safe(value):
    if isinstance(value, np.ndarray):
        return dict(dtype=str(value.dtype), shape=list(value.shape), values=safe(value.tolist()))
    if isinstance(value, np.generic):
        return safe(value.item())
    if isinstance(value, float) and not np.isfinite(value):
        return {'nonfinite_float': repr(value)}
    if isinstance(value, (tuple, list)):
        return [safe(v) for v in value]
    if isinstance(value, set):
        return [safe(v) for v in sorted(value)]
    if isinstance(value, dict):
        if all(isinstance(k,str) for k in value):
            return {k:safe(v) for k,v in value.items()}
        return dict(typed_mapping=[dict(key=key_record(k),value=safe(v)) for k,v in value.items()])
    if isinstance(value, Path):
        return str(value)
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if hasattr(value, '__array__'):
        return safe(np.asarray(value))
    raise TypeError('SG cannot retain state type '+type(value).__name__)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def atomic(path, writer):
    path = Path(path)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name+'.', delete=False) as f:
        temporary = Path(f.name)
        try:
            writer(f)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            temporary.unlink(missing_ok=True)
            raise
    try:
        os.replace(temporary, path)
        fd = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    finally:
        temporary.unlink(missing_ok=True)


def json_file(path, record):
    data = (json.dumps(safe(record), indent=2, allow_nan=False)+'\n').encode()
    atomic(path, lambda f:f.write(data))


def snapshot(algorithm, X, m, v, best_x, best_merit, selected, key, step):
    import jax
    arrays = {name:np.asarray(value).copy() for name,value in
              dict(X=X, m=m, v=v, best_x=best_x, best_merit=best_merit,
                   ages=algorithm.correction_age.ages,
                   rng_key=jax.random.key_data(key), selected=sorted(selected),
                   step=step, global_best=algorithm.best_feasible_loss_algo).items()}
    excluded = ('_sg', '_ws_index', 'correction_age')
    controller = {k:v for k,v in vars(algorithm).items() if k not in excluded}
    controller['correction_age'] = algorithm.correction_age.report()
    ws = algorithm._ws_index
    controller['donor_cache'] = None if ws is None else getattr(ws, '_donor_cache', {})
    controller['asset_state'] = 'Donor corpus/key arrays are immutable package assets; mutable donor cache retained.'
    controller['evidence_encoding'] = ('Audit schema1: arrays retain dtype/shape; non-string dictionary keys are typed records; '
        'tuple/list field distinction follows native source schema. Not a validated resume checkpoint.')
    return arrays, safe(controller)


def persist(directory, number, arrays, record):
    directory = Path(directory)
    path = directory/f'event-{number:02d}.npz'
    atomic(path, lambda f:np.savez_compressed(f, **arrays))
    record['arrays'] = dict(file=path.name, sha256=sha(path), keys=sorted(arrays))
    json_file(directory/f'event-{number:02d}.json', record)
    return dict(npz=record['arrays'], json=dict(file=f'event-{number:02d}.json',
                                              sha256=sha(directory/f'event-{number:02d}.json')))

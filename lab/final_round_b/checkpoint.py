"""Atomic durable arrays and hash-bound JSON; never pickle optimizer state."""
import hashlib
import json
import os
from pathlib import Path
import tempfile

import numpy as np

from .state import State


def _replace(directory, name, writer):
    fd, temporary = tempfile.mkstemp(dir=directory, prefix=f'.{name}.')
    try:
        with os.fdopen(fd, 'wb') as stream:
            writer(stream)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, directory / name)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def write_checkpoint(directory, state, metadata):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    _replace(directory, 'state.npz', lambda stream: np.savez(stream, **state.arrays()))
    digest = hashlib.sha256((directory / 'state.npz').read_bytes()).hexdigest()
    record = dict(metadata, schema='learn2design.B.state.v1', arrays_sha256=digest)
    data = (json.dumps(record, indent=2, allow_nan=False) + '\n').encode()
    _replace(directory, 'state.json', lambda stream: stream.write(data))
    return digest


def read_checkpoint(directory):
    directory = Path(directory)
    record = json.loads((directory / 'state.json').read_text())
    path = directory / 'state.npz'
    if hashlib.sha256(path.read_bytes()).hexdigest() != record['arrays_sha256']:
        raise ValueError('B checkpoint arrays hash mismatch')
    with np.load(path, allow_pickle=False) as data:
        if set(data.files) != set(State.__dataclass_fields__):
            raise ValueError('B checkpoint array inventory differs')
        state = State(**{name: data[name].copy() for name in data.files})
    return state, record


def write_screen(directory, algorithm):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    arrays = dict(candidates=algorithm.b_screen_candidates, merits=algorithm.b_screen_merits,
        loss=algorithm.b_screen_loss, feasible=algorithm.b_screen_feasible,
        seconds=algorithm.b_screen_times, selected_pool_ids=algorithm.b_selected_pool_ids)
    _replace(directory, 'screen.npz', lambda stream: np.savez(stream, **arrays))

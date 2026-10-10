"""Lossless numeric histories, serialized after optimization without pickle."""
from __future__ import annotations

import json
import os
from pathlib import Path
import time
import zipfile

import numpy as np

FIELDS = ('loss_history', 'grad_history', 'hessian_history', 'params_history',
          'time_steps', 'sensitivity_loss_history', 'penalty_history',
          'is_feasible_history', 'violations_history', 'power_hard_history',
          'power_soft_history', 'power_detector_history')
SCHEMA = 'learn2design.saved-objective-histories.v1'


def collect_histories(objective) -> dict[str, list]:
    """Copy public saved lists; do not evaluate, checkpoint, or remap all points."""
    return {name: getattr(objective, name) for name in FIELDS}


def _pack(rows: list) -> tuple[np.ndarray, list]:
    pieces, metadata, offset = [], [], 0
    for row in rows:
        if row is None:
            metadata.append(None)
            continue
        array = np.ascontiguousarray(np.asarray(row))
        if array.dtype.hasobject or array.dtype.kind not in 'biufc':
            raise ValueError('Objective history must contain numeric arrays or None')
        raw = array.reshape(-1).view(np.uint8)
        pieces.append(raw)
        metadata.append(dict(offset=offset, bytes=raw.size, dtype=array.dtype.str,
                             shape=list(np.asarray(row).shape)))
        offset += raw.size
    return (np.concatenate(pieces) if pieces else np.empty(0, np.uint8)), metadata


def write_histories(path: Path, histories: dict[str, list], metadata: dict) -> None:
    """Stream one packed field at a time, then atomically publish and fsync."""
    if set(histories) != set(FIELDS):
        raise ValueError('saved Objective history field set mismatch')
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f'.{path.name}.{os.getpid()}.{time.time_ns()}.tmp')
    descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        index = dict(schema=SCHEMA, metadata=metadata, histories={})
        with os.fdopen(descriptor, 'wb', closefd=False) as stream:
            with zipfile.ZipFile(stream, 'w', compression=zipfile.ZIP_STORED, allowZip64=True) as archive:
                for name in FIELDS:
                    data, rows = _pack(histories[name])
                    index['histories'][name] = rows
                    with archive.open(name + '.npy', 'w', force_zip64=True) as entry:
                        np.lib.format.write_array(entry, data, allow_pickle=False)
                encoded = json.dumps(index, sort_keys=True, allow_nan=False).encode()
                with archive.open('index.npy', 'w', force_zip64=True) as entry:
                    np.lib.format.write_array(entry, np.frombuffer(encoded, np.uint8), allow_pickle=False)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, path)
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        os.close(descriptor)
        temporary.unlink(missing_ok=True)


def read_histories(path: Path) -> tuple[dict[str, list], dict]:
    """Restore each saved row's exact dtype, shape, bytes, and None placement."""
    with np.load(path, allow_pickle=False) as archive:
        index = json.loads(archive['index'].tobytes())
        if index['schema'] != SCHEMA or set(index['histories']) != set(FIELDS):
            raise ValueError('saved history schema mismatch')
        histories = {}
        for name in FIELDS:
            packed, rows = archive[name], []
            for item in index['histories'][name]:
                if item is None:
                    rows.append(None)
                else:
                    start, end = item['offset'], item['offset'] + item['bytes']
                    rows.append(packed[start:end].copy().view(np.dtype(item['dtype'])).reshape(item['shape']))
            histories[name] = rows
    return histories, index['metadata']


def feasible_receipt(histories: dict[str, list], budget: float) -> dict:
    """Derive endpoint and full precision curve from admitted saved evaluations."""
    names = ('loss_history', 'is_feasible_history', 'params_history', 'time_steps')
    if len({len(histories[name]) for name in names}) != 1:
        raise ValueError('loss/feasibility/parameter/timestamp histories are not aligned')
    best, points, location, raw = np.inf, [], None, None
    for index, (loss, feasible, params, seconds) in enumerate(zip(*(histories[name] for name in names))):
        if loss is None or feasible is None or params is None:
            continue
        seconds = float(seconds)
        if not np.isfinite(seconds) or seconds < 0 or seconds > budget:
            raise ValueError('admitted history timestamp is outside the scored budget')
        loss = np.atleast_1d(np.asarray(loss)).reshape(-1)
        feasible = np.atleast_1d(np.asarray(feasible, bool)).reshape(-1)
        params = np.asarray(params).reshape(len(loss), -1)
        if feasible.shape != loss.shape:
            raise ValueError('saved batched loss and feasibility shapes differ')
        valid = feasible & np.isfinite(loss)
        if valid.any():
            batch = int(np.argmin(np.where(valid, loss, np.inf)))
            if float(loss[batch]) < best:
                best, raw = float(loss[batch]), params[batch].copy()
                location = dict(history_index=index, batch_index=batch, objective_seconds=seconds)
                points.append([seconds, best])
    return dict(best_feasible_loss=None if raw is None else best, curve=points,
                best_location=location, best_raw=None if raw is None else raw.tolist())

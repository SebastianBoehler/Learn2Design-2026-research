"""Persist a final campaign result or an exact serialization failure receipt."""

from pathlib import Path
import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen


def _nonfinite_paths(value, path='$'):
    if isinstance(value, dict):
        for key, item in value.items():
            yield from _nonfinite_paths(item, f'{path}.{key}')
    elif isinstance(value, (list, tuple)):
        for index, item in enumerate(value):
            yield from _nonfinite_paths(item, f'{path}[{index}]')
    elif isinstance(value, (float, np.floating)) and not np.isfinite(value):
        yield path


def save_result(directory: Path, row: dict) -> None:
    try:
        frozen(directory / 'result.json', row)
    except (TypeError, ValueError) as error:
        frozen(directory / 'serialization-failure.json', dict(
            source=row['source'], assignment=row['assignment'],
            allocation=row['allocation'], ended_at=row['ended_at'],
            status='serialization_failed',
            error=f'{type(error).__name__}: {error}',
            nonfinite_paths=list(_nonfinite_paths(row)), files=row['files']))
        raise

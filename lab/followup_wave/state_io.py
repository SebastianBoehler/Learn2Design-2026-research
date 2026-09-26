"""Hash-checked retained array reader for campaign diagnostics."""
import hashlib
import numpy as np
from lab.public_reference.screen_audit import array_identity


def load_record(directory, record):
    path = directory / record['file']
    if path.name != record['file'] or hashlib.sha256(path.read_bytes()).hexdigest() != record['sha256']:
        raise ValueError('retained artifact identity differs')
    with np.load(path, allow_pickle=False) as data:
        arrays = {name: data[name].copy() for name in data.files}
    if set(arrays) != set(record['arrays']) or any(
        array_identity(value) != record['arrays'][name] for name, value in arrays.items()
    ):
        raise ValueError('retained array identity differs')
    return arrays


def arrays(directory, record):
    """Validate a retained archive when its values are not otherwise needed."""
    load_record(directory, record)

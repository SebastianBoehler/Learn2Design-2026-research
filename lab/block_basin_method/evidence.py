"""Sparse exact transition arrays and complete final search state."""
import hashlib
import json
from pathlib import Path
import numpy as np


def save(path, row):
    with Path(path).open('x') as stream:
        json.dump(row,stream,allow_nan=False,indent=2)
        stream.write('\n')


class Evidence:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True,exist_ok=False)
        self.records = []

    def transition(self, step, seconds, **arrays):
        path = self.directory/f'transition-{len(self.records):03d}.npz'
        with path.open('xb') as stream: np.savez_compressed(stream,**arrays)
        row = dict(step=step,scored_seconds=seconds,file=path.name,
                   sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        self.records.append(row)

    def finish(self, summary, **state):
        path = self.directory/'final.npz'
        with path.open('xb') as stream: np.savez_compressed(stream,**state)
        summary['transitions'] = self.records
        summary['final_state_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        save(self.directory/'summary.json',summary)
        return summary

"""Compact, source-bound loss histories for the publication figure."""
import hashlib
import json
from .data import ROOT, PACKET, checked, curve

METHODS = ('Native', 'Fixed + Adam', 'BASIN', 'QN')


def value_at(history, minute):
    eligible = [loss for time, loss in history if time <= minute]
    return eligible[-1] if eligible else None


def load():
    packet = json.loads(PACKET.read_text())
    if packet['status'] != 'all_raw_and_science_validated':
        raise ValueError('Full raw validation required')
    panels = {str(k): {} for k in (423, 424)}
    for item in packet['arms']:
        directory = ROOT / item['directory']
        result_path = directory / 'result.json'
        if hashlib.sha256(result_path.read_bytes()).hexdigest() != item['result_sha256']:
            raise ValueError('Result hash differs from full verification')
        row = json.loads(result_path.read_text())
        panels[str(item['topology'])][item['method']] = extract(directory, row)
    for topology, indices in ((423, (0, 1)), (424, (2, 3))):
        for method, index in zip(METHODS[:2], indices):
            directory = ROOT / f'run_data/fixed-replication/retained-20260922/arms/{index}'
            row = json.loads((directory / 'result.json').read_text())
            panels[str(topology)][method] = extract(directory, row)
    return dict(panels=panels, verification_sha256=hashlib.sha256(PACKET.read_bytes()).hexdigest())


def extract(directory, row):
    points = curve(json.loads(checked(directory, row, 'curve.json').read_text()))
    if not points or points[-1][1] != row['loss']:
        raise ValueError('Curve endpoint does not reproduce the result')
    return dict(curve=points, endpoint=row['loss'], source=row['source'],
                curve_sha256=row['files']['curve.json'], directory=str(directory.relative_to(ROOT)),
                checkpoints={str(t): value_at(points, t) for t in (20, 30, 50, 60, 120, 240)})

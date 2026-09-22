"""Measured discovery traces and a sampled, hash-verified evaluation cloud."""
import hashlib
import json
from pathlib import Path
import numpy as np
from scipy.special import expit
from . import trajectories
from .terrain import terrain

ROOT = Path(__file__).resolve().parents[2]
PACKET = ROOT / 'run_data/architecture-search/complete-results-20260922/verification.json'


def checked(directory, row, name):
    path = directory / name
    if hashlib.sha256(path.read_bytes()).hexdigest() != row['files'][name]:
        raise ValueError(f'Artifact hash differs: {path}')
    return path


def curve(rows):
    best = float('inf')
    out = []
    for batch in rows:
        if batch['seconds'] > 14400:
            continue
        values = [v for v, feasible in zip(batch['losses'], batch['feasible'])
                  if feasible and v is not None and np.isfinite(v)]
        value = min(values, default=float('inf'))
        if value < best:
            best = value
            out.append([batch['seconds'] / 60, best])
    if out and out[-1][0] < 240:
        out.append([240., best])
    return out


def load_arm(item):
    directory = ROOT / item['directory']
    if hashlib.sha256((directory / 'result.json').read_bytes()).hexdigest() != item['result_sha256']:
        raise ValueError('Verified result hash differs')
    row = json.loads((directory / 'result.json').read_text())
    if row['source'] != item['source'] or row['loss'] != item['loss']:
        raise ValueError('Review packet/result identity differs')
    curves = curve(json.loads(checked(directory, row, 'curve.json').read_text()))
    if curves[-1][1] != row['loss']:
        raise ValueError('Endpoint does not reconstruct')
    events = [json.loads(line) for line in checked(directory, row, 'events.jsonl').read_text().splitlines()]
    discoveries = [e for e in events if e['event'] == 'feasible_improvement' and e['seconds'] <= 14400]
    if not discoveries or discoveries[-1]['loss'] != row['loss']:
        raise ValueError('Discovery endpoint differs')
    shards = sorted(n for n in row['files'] if n.startswith('evaluations-'))
    points, values, retained = [], [], []
    for name in shards:
        path = checked(directory, row, name)
        retained.append(name)
        with np.load(path, allow_pickle=False) as a:
            indices = np.flatnonzero(a['requested'] & np.isfinite(a['loss']) & (a['seconds'] <= 14400))
            # At most48 regularly spaced requested points per complete shard.
            selected = indices[np.unique(np.linspace(0, len(indices)-1, min(48, len(indices))).astype(int))] if len(indices) else []
            points.extend(a['points'][selected])
            values.extend(zip(a['seconds'][selected]/60, a['loss'][selected], a['feasible'][selected]))
    if not points:
        raise ValueError('No verified evaluation points available')
    return dict(method=item['method'], topology=item['topology'], source=row['source'],
        job=item['job_id'], directory=item['directory'], curve=curves,
        discovery_points=expit(np.asarray([e['params'] for e in discoveries])),
        discoveries=[[e['seconds']/60, e['loss']] for e in discoveries],
        points=expit(np.asarray(points)), values=np.asarray(values),
        retained_shards=len(retained), total_shards=len(shards),
        evidence={n: row['files'][n] for n in retained + ['curve.json', 'events.jsonl']})


def build():
    packet = json.loads(PACKET.read_text())
    if packet['status'] != 'all_raw_and_science_validated':
        raise ValueError('Complete raw validation is required')
    arms = [load_arm(item) for item in packet['arms']]
    panels = {}
    for topology in (423, 424):
        selected = [a for a in arms if a['topology'] == topology]
        # One equal-method-weight PCA basis per topology, in normalized coordinates.
        samples = []
        for a in selected:
            x = a['points']
            samples.append(x[np.linspace(0, len(x)-1, min(len(x), 1000)).astype(int)])
        size = min(map(len, samples))
        fit = np.concatenate([x[np.linspace(0,len(x)-1,size).astype(int)] for x in samples])
        mean = fit.mean(axis=0)
        _, singular, vectors = np.linalg.svd(fit-mean, full_matrices=False)
        variance = (singular[:2]**2 / np.sum(singular**2)).tolist()
        methods, terrain_points = [], []
        for a in selected:
            cloud = (a.pop('points')-mean) @ vectors[:2].T
            path = (a.pop('discovery_points')-mean) @ vectors[:2].T
            a['cloud'] = np.column_stack((cloud, a.pop('values'))).tolist()
            a['path'] = np.column_stack((path, np.asarray(a.pop('discoveries')))).tolist()
            directory = ROOT / a['directory']
            row = json.loads((directory / 'result.json').read_text())
            a['trajectories'], dense = trajectories.load(a['method'], directory, row, mean, vectors[:2], checked)
            terrain_points.append(dense)
            methods.append(a)
        controls = {}
        for method, index in [('Native',0 if topology == 423 else 2), ('Fixed + Adam',1 if topology == 423 else 3)]:
            directory = ROOT / f'run_data/fixed-replication/retained-20260922/arms/{index}'
            row = json.loads((directory/'result.json').read_text())
            path = checked(directory,row,'curve.json')
            c = curve(json.loads(path.read_text()))
            if c[-1][1] != row['loss']:
                raise ValueError('Control endpoint differs')
            controls[method] = dict(curve=c, sha256=row['files']['curve.json'])
            controls[method]['coordinate_coverage'] = ('Initial proposals only; Adam refinement coordinates not recorded'
                if method == 'Fixed + Adam' else 'Initial starts only; refinement coordinates not recorded')
            if method == 'Fixed + Adam':
                with np.load(checked(directory, row, 'proposals.npz'), allow_pickle=False) as proposals:
                    candidates = proposals['candidates']
                    xy = (expit(candidates.reshape(-1, candidates.shape[-1]))-mean) @ vectors[:2].T
                    times = np.repeat(proposals['events'][:, 2]/60, candidates.shape[1])
                    values = np.column_stack((xy, times, proposals['losses'].ravel(), proposals['feasible'].ravel()))
                    values = values[np.isfinite(values[:, 3]) & (values[:, 2] <= 240)]
                    selected_points = np.linspace(0, len(values)-1, min(2048, len(values))).astype(int)
                    controls[method]['proposal_cloud'] = values[selected_points].tolist()
                    controls[method]['proposal_phase_end_minute'] = float(times.max())
                    controls[method]['proposal_sha256'] = row['files']['proposals.npz']
        panels[str(topology)] = dict(methods=methods, controls=controls,
            terrain=terrain(np.concatenate(terrain_points)),
            dimension=fit.shape[1], variance=variance,
            projection_mean=mean.tolist(), projection_components=vectors[:2].tolist())
    return panels

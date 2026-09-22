"""Recover recorded optimizer states by request and slot; split every restart."""
import json
from collections import defaultdict
import numpy as np
from scipy.special import expit


def reconstruct(method, groups, events):
    segments, active = [], {}
    def add(slot, point, reset=False):
        if reset or slot not in active:
            active[slot] = dict(slot=int(slot), points=[])
            segments.append(active[slot])
        if np.isfinite(point[:4]).all() and point[2] <= 240:
            active[slot]['points'].append(point.tolist())
        else:
            active.pop(slot, None)
    if method == 'BASIN':
        replacements = iter(e for e in events if e['event'] == 'basin_replacement')
        event = next(replacements, None)
        for group in groups:
            while event and event['seconds']/60 < group[0, 2]:
                for slot in event['replaced']:
                    active.pop(slot, None)
                event = next(replacements, None)
            if len(group) > 16:
                raise ValueError('BASIN request exceeds sixteen slots')
            for slot, point in enumerate(group):
                add(slot, point)
    else:
        position = 0
        for event in events:
            kind = event['event']
            if kind == 'qn_start':
                slots = list(range(8))
            elif kind == 'qn_iteration':
                slots = event['accepted']
            elif kind == 'qn_restart':
                slots = [r['slot'] for r in event['replacements']]
            else:
                continue
            if not slots:
                continue
            group = groups[position]
            if len(group) != len(slots) or group[-1, 2] > event['seconds']/60:
                raise ValueError('QN event/request association differs')
            for slot, point in zip(slots, group):
                add(slot, point, reset=kind == 'qn_restart')
            position += 1
        if len(groups)-position > 1:
            raise ValueError('Unexplained QN gradient requests')
    out = []
    for segment in segments:
        points = np.asarray(segment['points'])
        if not len(points):
            continue
        # Preserve endpoints and the best feasible evaluated state in each segment.
        indices = np.linspace(0, len(points)-1, min(180, len(points))).astype(int)
        feasible = np.flatnonzero(points[:, 4])
        if len(feasible):
            indices = np.append(indices, feasible[np.argmin(points[feasible, 3])])
        out.append(dict(slot=segment['slot'], points=points[np.unique(indices)].tolist(),
                        recorded_states=len(points)))
    return out


def load(method, directory, row, mean, components, checked):
    groups = defaultdict(list)
    feasible_points = []
    for name in sorted(n for n in row['files'] if n.startswith('evaluations-')):
        with np.load(checked(directory, row, name), allow_pickle=False) as data:
            mask = data['requested'] & (data['seconds'] <= 14400)
            indices = np.flatnonzero(mask)
            xy = (expit(data['points'][indices])-mean) @ components.T
            values = np.column_stack((xy, data['seconds'][indices]/60,
                                      data['loss'][indices], data['feasible'][indices]))
            valid = np.isfinite(values[:, 3]) & values[:, 4].astype(bool)
            feasible_points.extend(values[valid][:, [0, 1, 3]])
            for point, gradient, request in zip(values, data['gradient_call'][indices], data['request_id'][indices]):
                if gradient:
                    groups[int(request)].append(point)
    events = [json.loads(line) for line in checked(directory, row, 'events.jsonl').read_text().splitlines()]
    paths = reconstruct(method, [np.asarray(g) for g in groups.values()], events)
    return paths, np.asarray(feasible_points)

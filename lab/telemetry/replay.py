"""Validate immutable candidate ancestry before any trajectory rendering."""
import json
import math

import numpy as np


def read_trajectory(blob):
    if not blob.endswith(b'\n'):
        raise ValueError('trajectory has an incomplete final record; retry after writer flush')
    rows = [json.loads(line) for line in blob.splitlines()]
    if not rows or rows[0].get('kind') != 'identity' or rows[0].get('schema_version') != 2:
        raise ValueError('trajectory schema differs')
    header, frames, events, active, known = rows[0], [], [], [], set()
    previous, last_eval, ended = -1., 0, False
    for row in rows:
        seconds = row['seconds']
        if not math.isfinite(seconds) or seconds < previous or ended:
            raise ValueError('nonmonotonic or post-terminal trajectory')
        previous = seconds
        kind = row['kind']
        if kind == 'evaluated':
            z = np.asarray(row['vectors'], dtype=float)
            ids, evaluations = row['candidate_ids'], row['evaluation_ids']
            n = len(ids)
            if (z.ndim != 2 or z.shape != (n, len(header['base']['bounds'][0]))
                    or not np.isfinite(z).all() or len(set(ids)) != n
                    or len(row['losses']) != n or len(row['feasible']) != n
                    or len(evaluations) != n or any(type(e) is not int for e in evaluations)
                    or evaluations != list(range(last_eval + 1, last_eval + n + 1)) and
                    (not evaluations or evaluations[0] <= last_eval or
                     evaluations != list(range(evaluations[0], evaluations[0] + n)))
                    or row['frame'] != len(frames)):
                raise ValueError('invalid evaluated frame')
            if any(type(v) is not bool for v in row['feasible']) or any(
                    v is not None and not math.isfinite(v) for v in row['losses']):
                raise ValueError('invalid loss/feasibility')
            if not active:
                active = ids.copy()
                known.update(ids)
            if ids != active:
                raise ValueError('candidate changed without replacement event')
            last_eval = evaluations[-1]
            frames.append(row)
        elif kind == 'replacement':
            slot = row['slot']
            if not 0 <= slot < len(active) or active[slot] != row['previous_id'] or row['candidate_id'] in known:
                raise ValueError('invalid replacement identity')
            parent = row['parent']
            if parent is not None:
                if not 0 <= parent['frame'] < len(frames):
                    raise ValueError('unknown parent frame')
                frame = frames[parent['frame']]
                i = parent['slot']
                if (not 0 <= i < len(frame['candidate_ids']) or
                        frame['candidate_ids'][i] != parent['candidate_id'] or
                        frame['evaluation_ids'][i] != parent['evaluation_id']):
                    raise ValueError('parent is not the recorded evaluated point')
            active[slot] = row['candidate_id']
            known.add(row['candidate_id'])
            events.append(row)
        elif kind == 'reset':
            if any(not 0 <= i < len(active) for i in row['slots']) or row['candidate_ids'] != [active[i] for i in row['slots']]:
                raise ValueError('invalid reset identity')
            events.append(row)
        elif kind == 'terminal':
            if row['frames'] != len(frames) or row['events'] != len(events):
                raise ValueError('terminal counts differ')
            ended = True
        elif kind not in ('identity', 'coverage_gap'):
            raise ValueError('unknown trajectory record')
    return dict(identity=header, frames=frames, events=events,
                gaps=[r for r in rows if r['kind'] == 'coverage_gap'],
                terminal=rows[-1] if ended else None)

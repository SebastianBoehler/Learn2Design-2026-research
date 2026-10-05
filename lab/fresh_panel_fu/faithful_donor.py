"""Alternate exact and perturbed donor births in the protected P portfolio."""
import hashlib
import json
from pathlib import Path

import numpy as np

from lab.public_reference.screen_audit import retain
from . import portfolio
from .state_io import load_record


DONOR_BIRTH = (
    '                                Xnp[ci] = np.asarray(_to_unbounded(cands[pick][None, :]))[0] \\\n'
    '                                    + self._ksig(j) * rng.standard_normal(n)'
)
OBSERVE = '            losses_np = np.asarray(losses, dtype=np.float64)'
BIRTH_REPLACEMENT = (
    '                                _faithful_base = np.asarray(_to_unbounded(cands[pick][None, :]))[0]\n'
    '                                _faithful_sigma = self._ksig(j)\n'
    '                                _faithful_draw = rng.standard_normal(n)\n'
    '                                Xnp[ci] = self._faithful_birth(\n'
    '                                    step, ci, cand_donors[pick], _faithful_base,\n'
    '                                    _faithful_draw, _faithful_sigma, obj)'
)
OBSERVE_REPLACEMENT = '            self._faithful_observe(step, obj, losses, feas_j)\n' + OBSERVE


def modified_source(original):
    """Change one donor branch; retain every original random draw and P hook."""
    if original.count(DONOR_BIRTH) != 1 or original.count(OBSERVE) != 1:
        raise ValueError('faithful donor source anchor differs')
    return original.replace(DONOR_BIRTH, BIRTH_REPLACEMENT, 1).replace(
        OBSERVE, OBSERVE_REPLACEMENT, 1)


class SourceView:
    """Supply modified bytes while preserving the asset's dataset-relative path."""

    def __init__(self, path, content):
        self.path, self.content = path, content

    def read_text(self):
        return self.content

    def __str__(self):
        return str(self.path)


class Tickets:
    def __init__(self, inner, directory, row):
        self.inner, self.directory = inner, directory
        self.record = row['faithful_donor'] = dict(version=1, tickets=[],
            ordinal_rule='even exact; odd original sigma', simulator_evaluations_added=0)

    def birth(self, step, slot, donor, base, draw, sigma, obj):
        ordinal = len(self.record['tickets'])
        base, draw = np.asarray(base, dtype=np.float64), np.asarray(draw, dtype=np.float64)
        if base.ndim != 1 or draw.shape != base.shape or not np.isfinite(base).all() or not np.isfinite(draw).all():
            raise ValueError('invalid donor birth vectors')
        perturb = base + float(sigma) * draw
        faithful = ordinal % 2 == 0
        birth = base.copy() if faithful else perturb.copy()
        artifact = retain(self.directory / f'faithful-ticket-{ordinal:04d}.npz',
            dict(base=base, draw=draw, would_perturb=perturb, birth=birth))
        topology, distance, loss, index = donor
        ticket = dict(ordinal=ordinal, step=int(step), slot=int(slot),
            lineage=int(self.inner._portfolio.ids[slot]), seconds=float(obj.time_elapsed),
            donor=dict(topology=str(topology), distance=float(distance),
                       loss=float(loss), entry_index=int(index)),
            sigma=float(sigma), faithful=faithful, artifact=artifact, returns=[])
        self.record['tickets'].append(ticket)
        return birth

    def observe(self, step, obj, losses, feasible):
        values, flags = np.asarray(losses).reshape(-1), np.asarray(feasible).reshape(-1)
        if len(values) != 16 or len(flags) != 16 or len(obj.time_steps) < 2:
            raise ValueError('faithful return requires two complete eight-slot calls')
        scored_times = np.repeat(np.asarray(obj.time_steps[-2:], dtype=float), 8)
        ids = self.inner._portfolio.ids
        first = int(obj.eval_count) - len(values)
        for ticket in self.record['tickets']:
            slot, age = ticket['slot'], int(step) - ticket['step']
            if not 0 < age <= 256 or slot >= len(values) or ids[slot] != ticket['lineage']:
                continue
            value = float(values[slot])
            if bool(flags[slot]) and np.isfinite(value):
                ticket['best_feasible'] = min(ticket.get('best_feasible', float('inf')), value)
            if age in (1, 32, 256):
                ticket['returns'].append(dict(age=age, eval_index=first + slot,
                    seconds=float(scored_times[slot]), feasible=bool(flags[slot]),
                    loss=value if np.isfinite(value) else None,
                    best_feasible=ticket.get('best_feasible')))


def build(path, directory, row, seed):
    original = path.read_text()
    modified = modified_source(original)
    parent_fork = portfolio.source_text(original)
    actual_fork = portfolio.source_text(modified)
    source_file = directory / 'faithful-source.py'
    source_file.write_text(modified)
    algorithm = portfolio.build(SourceView(path, modified), directory, row, seed)
    if row['algorithm_source']['fork_sha256'] != hashlib.sha256(actual_fork.encode()).hexdigest():
        raise ValueError('faithful source fork differs')
    row['algorithm_source'].update(parent_original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        parent_fork_sha256=hashlib.sha256(parent_fork.encode()).hexdigest(),
        intervention_sha256=hashlib.sha256(modified.encode()).hexdigest())
    row['faithful_source'] = dict(file=source_file.name,
        sha256=hashlib.sha256(source_file.read_bytes()).hexdigest())
    row['method_mechanism']['method'] = 'FAITHFUL_DONOR'
    tickets = Tickets(algorithm.inner, directory, row)
    algorithm.inner._faithful_birth = tickets.birth
    algorithm.inner._faithful_observe = tickets.observe
    return algorithm


def verify(row, directory, pilot=False):
    mechanism = row['method_mechanism']
    if mechanism.get('method') != 'FAITHFUL_DONOR':
        raise ValueError('faithful method identity differs')
    mechanism['method'] = 'PORTFOLIO'
    try:
        parent = portfolio.verify(row, directory, pilot)
    finally:
        mechanism['method'] = 'FAITHFUL_DONOR'
    source = (directory / row['faithful_source']['file']).read_bytes()
    if hashlib.sha256(source).hexdigest() != row['faithful_source']['sha256']:
        raise ValueError('faithful source bytes differ')
    if hashlib.sha256(portfolio.source_text(source.decode()).encode()).hexdigest() != row['algorithm_source']['fork_sha256']:
        raise ValueError('faithful fork hash differs')
    tickets = row['faithful_donor']['tickets']
    audit = [e for e in row['portfolio_audit']['events'] if e['kind'] == 'donor-restart']
    if (len(tickets) != len(audit) or
            row['faithful_donor']['simulator_evaluations_added'] != 0):
        raise ValueError('faithful ticket count differs')
    curve = json.loads((directory / 'curve.json').read_text())
    logged = [(loss, flag, event['seconds']) for event in curve
              for loss, flag in zip(event['losses'], event['feasible'], strict=True)]
    for ordinal, (ticket, event) in enumerate(zip(tickets, audit, strict=True)):
        if (ticket['ordinal'] != ordinal or ticket['faithful'] != (ordinal % 2 == 0) or
                any(ticket[k] != event[k] for k in ('step', 'slot', 'lineage', 'donor'))):
            raise ValueError('faithful donor event differs')
        data = load_record(directory, ticket['artifact'])
        base, draw, perturb, birth = (data[k] for k in ('base', 'draw', 'would_perturb', 'birth'))
        np.testing.assert_array_equal(perturb, base + ticket['sigma'] * draw)
        np.testing.assert_array_equal(birth, base if ticket['faithful'] else perturb)
        for item in ticket['returns']:
            loss, flag, seconds = logged[item['eval_index']]
            if (item['age'] not in (1, 32, 256) or item['loss'] != loss or
                    item['feasible'] != flag or item['seconds'] != seconds):
                raise ValueError('faithful measured return differs')
    return dict(**parent, faithful_tickets=len(tickets),
                faithful_activated=bool(tickets))

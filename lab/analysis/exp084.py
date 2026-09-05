"""Recompute the prospective basin screen from raw rows, without an evaluator."""
import hashlib
import json
import math
from pathlib import Path
import statistics

from lab.basin_selection import select_chain
from lab.campaigns.runtime_provenance import validate_runtime_provenance
from lab.experiments.exp084 import protocol


def require(condition, message):
    if not condition:
        raise ValueError(message)


def finite(value):
    return type(value) in (int, float) and math.isfinite(value)


def validate_identity(row, probe, source):
    for record in (row, probe):
        require(record.get('experiment') == protocol.EXPERIMENT, 'experiment mismatch')
        require(record.get('source') == source, 'source mismatch')
    for record in (row, probe):
        runtime = record['runtime']
        validate_runtime_provenance(runtime, expected_evaluator=protocol.EXPECTED_EVALUATOR)
        jax = runtime['jax']
        require(jax['default_backend'] == 'gpu' and jax['enable_x64'] is True and
                len(jax['devices']) == 1 and jax['devices'][0]['device_kind'] == protocol.GPU_KIND,
                'incompatible accelerator runtime')
    require(probe.get('status') == 'success', 'unsuccessful probe')
    require(probe.get('objective_evaluations') == 0, 'probe performed evaluations')
    topology, optimizer, proposal, arm = (row[k] for k in
        ('topology_seed', 'optimizer_seed', 'proposal_seed', 'arm'))
    require(row.get('task_id') == protocol.task_id(topology, optimizer, proposal, arm), 'task mismatch')
    require(row.get('identity') == probe['identities'][str(topology)], 'base/proposal identity mismatch')
    require(row.get('control_sha256') == protocol.CONTROL_SHA256, 'control mismatch')
    require(row.get('donor_sha256') == protocol.DONOR_SHA256, 'donor mismatch')


def validate_row(row, probe, source):
    validate_identity(row, probe, source)
    require(row.get('status') == 'success', 'unsuccessful row')
    arm = row['arm']
    require(row.get('budget_seconds') == 3600, 'budget mismatch')
    require(finite(row.get('scored_seconds')) and row['scored_seconds'] >= 3600, 'incomplete clock')
    events = row.get('trace')
    require(isinstance(events, list) and bool(events), 'missing trace')
    best, previous, best_time = None, 0., None
    for index, event in enumerate(events, 1):
        require(event.get('eval_count') == index, 'nonsequential evaluation count')
        elapsed, loss = event.get('elapsed_seconds'), event.get('loss')
        require(finite(elapsed) and previous <= elapsed <= 3600, 'invalid trace clock')
        require(loss is None or finite(loss), 'nonfinite recorded loss')
        require(type(event.get('feasible')) is bool, 'invalid feasibility')
        if event['feasible']:
            require(finite(loss), 'feasible event without finite loss')
            if best is None or loss < best:
                best, best_time = loss, elapsed
        require(event.get('best_feasible_loss') == best, 'incorrect trace incumbent')
        previous = elapsed
    require(row.get('best_feasible_loss') == best, 'incorrect final incumbent')
    if arm == 'control':
        require(row.get('details') is None, 'unexpected control stages')
    else:
        details = row['details']
        selected, selection = select_chain(details['screening'])
        require(details['selection'] == selection, 'incorrect chain selection')
        finals = details['final_chains']
        require(len(finals) == 4, 'incorrect chain count')
        for index, (screen, final) in enumerate(zip(details['screening'], finals)):
            require(type(screen['steps']) is int and screen['steps'] > 0, 'empty screen')
            require(type(final['steps']) is int and final['steps'] >= screen['steps'], 'invalid steps')
            if index != selected:
                require(final == screen, 'unselected chain changed')
        require(sum(c['steps'] for c in finals) == len(events), 'chain evaluation count mismatch')
        feasible = [c['best_feasible_loss'] for c in finals if c['best_feasible_loss'] is not None]
        require((min(feasible) if feasible else None) == best, 'chain incumbent mismatch')
    return {'task_id': row['task_id'], 'topology_seed': row['topology_seed'], 'arm': arm,
            'best_feasible_loss': best, 'eval_count': len(events), 'time_to_best_seconds': best_time}


def validate_campaign(summary, raw_dir, probe, source):
    require(summary.get('status') == 'success', 'incomplete campaign')
    require(summary.get('source') == source and summary.get('experiment') == protocol.EXPERIMENT,
            'campaign identity mismatch')
    references = summary['rows']
    expected = {protocol.task_id(*task) for task in protocol.tasks()}
    require(len(references) == len(expected) and {r['task_id'] for r in references} == expected,
            'incomplete or duplicate matrix')
    metrics = {}
    for ref in references:
        require(ref['file'] == ref['task_id'] + '.json', 'unexpected raw filename')
        data = (Path(raw_dir) / ref['file']).read_bytes()
        require(hashlib.sha256(data).hexdigest() == ref['sha256'], 'raw hash mismatch')
        row = validate_row(json.loads(data), probe, source)
        require(row['task_id'] == ref['task_id'], 'reference identity mismatch')
        metrics[row['topology_seed'], row['arm']] = row['best_feasible_loss']
    require(all(finite(value) for value in metrics.values()),
            'at least one arm has no feasible score; report failure, do not drop topology')
    pairs = []
    for topology in protocol.TOPOLOGIES:
        control, random, corpus = (metrics[topology, arm] for arm in protocol.ARMS)
        pairs.append({'topology_seed': topology, 'random_minus_control': random - control,
                      'corpus_minus_control': corpus - control, 'corpus_minus_random': corpus - random})
    gates = {}
    for arm in ('random', 'corpus'):
        deltas = [p[arm + '_minus_control'] for p in pairs]
        mean, median, wins, harm = statistics.mean(deltas), statistics.median(deltas), sum(d < 0 for d in deltas), max(deltas)
        gates[arm] = {'mean_delta': mean, 'median_delta': median, 'wins': wins, 'worst_harm': harm,
                     'consideration_gate': mean < 0 and median < 0 and wins >= 3 and harm <= .75}
    return {'pairs': pairs, 'gates': gates, 'promotion_authorized': False}

"""One prospective arm with durable raw checkpoints and frozen identities."""
import argparse
import importlib.util
import json
from pathlib import Path
import signal
import traceback

from lab.basin_optimizer import run_four_chains
from lab.campaigns.durable_json import write_json_durable
from . import protocol
from .identity import CONTROL, require_inputs, require_source
from .shared import observe_warmup, prepare, runtime, trace


def run(topology, optimizer, proposal, arm, output, source, probe):
    task = protocol.task_id(topology, optimizer, proposal, arm)
    require_source(source)
    if any(p.exists() for p in (output, output.with_suffix('.probe.json'), output.with_suffix('.partial.json'), output.with_suffix('.warmup.json'))):
        raise ValueError('refusing to overwrite a completed arm')
    expected_probe = json.loads(probe.read_text())
    if (expected_probe['source'] != source or expected_probe['status'] != 'success'
            or expected_probe.get('experiment') != protocol.EXPERIMENT
            or expected_probe.get('objective_evaluations') != 0):
        raise ValueError('probe does not authorize this source')
    provenance = runtime()
    objective, random, corpus, identity = prepare(topology, optimizer, proposal, require_inputs())
    expected = expected_probe['identities'][str(topology)]
    if identity != expected:
        raise ValueError('probe-bound base or proposal drift')
    metadata = {'experiment': protocol.EXPERIMENT, 'task_id': task,
        'topology_seed': topology, 'optimizer_seed': optimizer, 'proposal_seed': proposal,
        'arm': arm, 'budget_seconds': 3600, 'source': source, 'identity': identity,
        'runtime': provenance, 'control_sha256': protocol.CONTROL_SHA256,
        'donor_sha256': protocol.DONOR_SHA256, 'promotion_authorized': False}
    write_json_durable(output.with_suffix('.probe.json'), metadata | {'objective_evaluations': 0})
    observe_warmup(objective, lambda row: write_json_durable(
        output.with_suffix('.warmup.json'), metadata | row))
    original = objective.value_and_grad_aux

    def observed(params):
        result = original(params)
        if objective.eval_count % 256 == 0:
            write_json_durable(output.with_suffix('.partial.json'), metadata | {
                'status': 'partial', 'trace': trace(objective), 'scored_seconds': float(objective.time_elapsed)})
        return result

    objective.value_and_grad_aux = observed

    def terminated(signum, frame):
        raise RuntimeError(f'worker received signal {signum}')

    signal.signal(signal.SIGTERM, terminated)
    try:
        if arm == 'control':
            spec = importlib.util.spec_from_file_location('exact_submission48', CONTROL)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            module.MyAlgorithm().optimize(objective, init_params=random[0], random_seed=optimizer)
            details = None
        else:
            details = run_four_chains(objective, random if arm == 'random' else corpus)
        history = trace(objective)
        if objective.time_elapsed < 3600 or not history:
            raise ValueError('arm did not complete its scored budget')
        row = metadata | {'status': 'success', 'trace': history, 'details': details,
                           'scored_seconds': float(objective.time_elapsed),
                           'best_feasible_loss': history[-1]['best_feasible_loss']}
    except BaseException:
        write_json_durable(output, metadata | {'status': 'failed', 'trace': trace(objective),
                           'error': traceback.format_exc(), 'scored_seconds': float(objective.time_elapsed)})
        raise
    write_json_durable(output, row)
    return row


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    for name in ('topology', 'optimizer', 'proposal'):
        p.add_argument('--' + name, type=int, required=True)
    p.add_argument('--arm', choices=protocol.ARMS, required=True)
    for name in ('output', 'probe'):
        p.add_argument('--' + name, type=Path, required=True)
    p.add_argument('--source', required=True)
    run(**vars(p.parse_args()))

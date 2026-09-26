"""Run one prospective arm with source, clock, and raw-array evidence."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace
import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.runtime_provenance import collect_runtime_provenance
from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2
from lab.public_panel.evidence import runtime_gate
from lab.parallel_context import prepare
from lab.public_panel.context import corpus_probe
from lab.architecture_search.worker import curve
from .protocol import assignment, pilot_assignment, FRESH_SEEDS, PILOT_SECONDS, SECONDS


def run(root, index=None, pilot=False):
    from lab.architecture_search.bootstrap import prepare as setup
    source = setup(root)
    sys.path.insert(0, str(root/'dependencies'))
    from dfbench import Objective
    from .policy import build

    case = pilot_assignment() if pilot else assignment(index)
    allocation = 'pilot' if pilot else f'lane-{index}'
    ident = json.loads((root/allocation/'identity.json').read_text())
    expected = dict(source_sha256=source, job_id=os.environ['SLURM_JOB_ID'],
                    cluster='galvani', user='gfh527', account='gehler')
    if any(ident[k] != v for k, v in expected.items()):
        raise ValueError('allocation identity differs')
    directory = root/('pilots/pilot' if pilot else f'arms/{index}')
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    row = dict(source=source, assignment=case, allocation=ident, runtime=runtime,
               full_runtime=collect_runtime_provenance_v2(), method=case['method'],
               horizon='mechanics1200' if pilot else 'full14400')

    class LoggedObjective(Objective):
        @property
        def budget_exceeded(self):
            return super().budget_exceeded or (pilot and self.time_elapsed >= PILOT_SECONDS)

        def start_logging(self, *args, **kwargs):
            if self.eval_count != 0:
                raise ValueError('preclock evaluations')
            value = super().start_logging(*args, **kwargs)
            frozen(directory/'scored-start.json', dict(source=source, assignment=case,
                entry_eval_count=0, at=datetime.now(timezone.utc).isoformat()))
            return value

    obj = None
    try:
        obj, _, base = prepare(case['topology_seed'], case['optimizer_seed'],
            case['proposal_seed'], SECONDS, objective_factory=LoggedObjective)
        reference = root/'package/assets/rank4_compatible.py'
        alg = build(reference, case['method'], directory, row, case['proposal_seed'])
        row.update(identity=base, public_bounds=np.asarray(obj.bounds).tolist(),
                   corpus=corpus_probe(obj, SimpleNamespace(module=alg.module)),
                   entry_eval_count=int(obj.eval_count))
        prior = json.loads((root/'repo/lab/next_search/prior.json').read_text())
        topology = obj.problem_spec['params']['topology']
        if case['topology_seed'] in FRESH_SEEDS:
            if base['base_hash'] in prior['base_hashes'] or topology in prior['topologies']:
                raise ValueError('reserved topology/base collides with history')
        row['graph_equivalence_closure_verified'] = False
        frozen(directory/'pre-evaluation.json', row)
        alg.optimize(obj, random_seed=case['optimizer_seed'])
        from lab.public_reference.phases import mechanism_failures
        if mechanism_failures(alg.phase_log):
            raise ValueError('algorithm phase failure')
        row.update(phase_log=alg.phase_log, correction_age=alg.correction_age.report())
        trace = curve(obj)
        frozen(directory/'curve.json', trace)
        best = min((loss for event in trace if event['seconds'] <= SECONDS
                    for loss, feasible in zip(event['losses'], event['feasible'], strict=True)
                    if feasible and loss is not None), default=None)
        target = PILOT_SECONDS if pilot else SECONDS
        if best is None or trace[-1]['seconds'] < target-30 or not target <= obj.time_elapsed <= target+30:
            raise ValueError('incomplete feasible arm')
        row.update(status='success', loss=best, eval_count=int(obj.eval_count),
                   scored_seconds=float(obj.time_elapsed))
    except BaseException:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        if obj is not None and not (directory/'curve.json').exists():
            frozen(directory/'curve.json', curve(obj))
        row['files'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in directory.iterdir() if p.is_file()}
        row['ended_at'] = datetime.now(timezone.utc).isoformat()
        frozen(directory/'result.json', row)
    frozen(directory/'validated.json', dict(source=source, assignment=case,
        result_sha256=hashlib.sha256((directory/'result.json').read_bytes()).hexdigest()))
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int)
    parser.add_argument('--pilot', action='store_true')
    run(**vars(parser.parse_args()))

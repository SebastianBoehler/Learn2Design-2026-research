"""One frozen science or mechanics arm using the public Objective lifecycle."""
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
from lab.public_reference.screen_audit import retain
from lab.public_reference.phases import mechanism_failures
from lab.architecture_search.evaluation import Evaluator, BudgetDone
from lab.architecture_search.worker import curve
from .protocol import assignment, PILOT_SECONDS, FRESH_SEEDS, DEADLINE_UTC


class PilotEvaluator(Evaluator):
    @property
    def exhausted(self):
        return super().exhausted or self.elapsed >= PILOT_SECONDS


def run(root, index, pilot=False):
    from lab.architecture_search.bootstrap import prepare as setup
    source = setup(root)
    sys.path.insert(0, str(root/'dependencies'))
    from dfbench import Objective
    from lab.architecture_search.initialization import build
    from lab.cma_population.policy import build as control_build
    case = assignment(index)
    if pilot and index >= 3:
        raise ValueError('pilot must be one of three registered candidates')
    allocation = f'pilot-{index}' if pilot else f'lane-{index}'
    ident = json.loads((root/allocation/'identity.json').read_text())
    expected = dict(source_sha256=source, job_id=os.environ['SLURM_JOB_ID'],
                    cluster='galvani', user='gfh527', account='gehler')
    if any(ident[k] != v for k,v in expected.items()):
        raise ValueError('allocation differs')
    directory = root / ('pilots' if pilot else 'arms') / str(index)
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    row = dict(source=source, assignment=case, allocation=ident, runtime=runtime,
               full_runtime=collect_runtime_provenance_v2(), method=case['method'],
               horizon='mechanics600' if pilot else 'full14400')

    class LoggedObjective(Objective):
        def start_logging(self, *args, **kwargs):
            if datetime.now(timezone.utc) >= datetime.fromisoformat(DEADLINE_UTC):
                raise ValueError('latest scored-start boundary passed; no shortened arm')
            if self.eval_count != 0:
                raise ValueError('preclock evaluations')
            value = super().start_logging(*args, **kwargs)
            frozen(directory/'scored-start.json', dict(source=source, assignment=case,
                entry_eval_count=0, at=datetime.now(timezone.utc).isoformat()))
            return value

    obj = evaluator = None
    try:
        obj, _, base = prepare(case['topology_seed'], case['optimizer_seed'],
            case['proposal_seed'], 14400, objective_factory=LoggedObjective)
        reference = root/'package/assets/rank4_compatible.py'
        alg, module = build(reference, directory, row)
        row.update(identity=base, corpus=corpus_probe(obj, SimpleNamespace(module=module)),
                   entry_eval_count=int(obj.eval_count))
        prior = json.loads((root/'repo/lab/flight_search/prior.json').read_text())
        if case['topology_seed'] in FRESH_SEEDS:
            topology = obj.problem_spec['params']['topology']
            if base['base_hash'] in prior['base_hashes'] or topology in prior['topologies']:
                raise ValueError('reserved case collides with historical data')
        else:
            controls = json.loads((root/'repo/lab/landscape_search/prior.json').read_text())
            if base != controls['cases'][str(case['topology_seed'])]['identity']:
                raise ValueError('development base differs')
        excluded = []
        for seed in (423,424,425,426):
            context,_,_ = prepare(seed,199682+seed,200682+seed,14400)
            excluded.append(context.problem_spec['params']['topology'])
            corpus_probe(context,SimpleNamespace(module=module))
        if len(set(excluded)) != 4:
            raise ValueError('reserved topology duplication')
        row['donor_excluded_topologies'] = excluded
        row['graph_equivalence_closure_verified'] = False
        frozen(directory/'pre-evaluation.json', row)
        if case['method'] in ('N', 'U', 'S'):
            alg = control_build(reference, case['method'], directory, row, case['proposal_seed'])
            alg.optimize(obj, random_seed=case['optimizer_seed'])
            if mechanism_failures(alg.phase_log):
                raise ValueError('control phase failure')
            row.update(phase_log=alg.phase_log, correction_age=alg.correction_age.report())
        else:
            from . import recombination, coupling, joint
            if case['method'] == 'JOINT':
                starts, candidates, merits = joint.initialize(obj, reference.parent, directory, row,
                    case['proposal_seed'])
            else:
                starts, candidates, merits = alg.optimize(obj, random_seed=case['optimizer_seed'])
                row['initialization_phases'] = alg.phase_log
            row['selected_starts'] = retain(directory/'selected-starts.npz', dict(candidates=starts))
            evaluator = (PilotEvaluator if pilot else Evaluator)(obj, directory)
            solver = dict(DE=recombination, COUPLING=coupling, JOINT=joint)[case['method']]
            try:
                solver.run(evaluator, starts, candidates, merits,
                           np.random.default_rng(case['proposal_seed']))
            except BudgetDone:
                if not evaluator.exhausted:
                    raise ValueError('premature budget termination')
            row['search_evidence'] = evaluator.close()
            evaluator = None
        trace = curve(obj)
        frozen(directory/'curve.json', trace)
        best = min((loss for e in trace if e['seconds'] <= 14400
                    for loss, flag in zip(e['losses'], e['feasible'], strict=True)
                    if flag and loss is not None), default=None)
        target = PILOT_SECONDS if pilot else 14400
        if best is None or trace[-1]['seconds'] < target-30 or not target <= obj.time_elapsed <= target+30:
            raise ValueError('incomplete feasible arm')
        row.update(status='success', loss=best, eval_count=int(obj.eval_count),
                   scored_seconds=float(obj.time_elapsed))
    except BaseException:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        if evaluator is not None:
            row['search_evidence'] = evaluator.close()
        if obj is not None and not (directory/'curve.json').exists():
            frozen(directory/'curve.json', curve(obj))
        row['files'] = {p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in directory.iterdir() if p.is_file()}
        row['ended_at'] = datetime.now(timezone.utc).isoformat()
        frozen(directory/'result.json', row)
    frozen(directory/'validated.json', dict(source=source, assignment=case,
        result_sha256=hashlib.sha256((directory/'result.json').read_bytes()).hexdigest()))
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    parser.add_argument('--pilot', action='store_true')
    run(**vars(parser.parse_args()))

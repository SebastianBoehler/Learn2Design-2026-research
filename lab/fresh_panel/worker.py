"""One complete submitted-policy or power-policy run on a frozen fresh case."""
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
from lab.parallel_context import prepare
from lab.public_panel.context import corpus_probe
from lab.public_panel.evidence import runtime_gate
from lab.followup_wave.aux_capture import Capture
from lab.followup_wave.protocol import feasible_best
from lab.followup_wave.worker import curve
from .protocol import assignment, require_base, SECONDS
from .result_persistence import save_result


def run(root, index):
    from lab.followup_wave.bootstrap import prepare as bootstrap
    source = bootstrap(root)
    sys.path.insert(0, str(root / 'dependencies'))
    from dfbench import Objective

    case = assignment(index)
    allocation = f'arm-{index}'
    ident = json.loads((root / allocation / 'identity.json').read_text())
    if any(ident[k] != v for k, v in dict(source_sha256=source,
            job_id=os.environ['SLURM_JOB_ID'], cluster='galvani',
            user='gfh527', account='gehler').items()):
        raise ValueError('allocation identity differs')
    directory = root / 'arms' / str(index)
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    row = dict(source=source, assignment=case, allocation=ident, runtime=runtime,
        full_runtime=collect_runtime_provenance_v2(), method=case['method'],
        horizon='full14400', reused_development_case=False)

    class LoggedObjective(Objective):
        def vmap_value_and_grad_aux(self, x, *args, **kwargs):
            import time
            started = time.perf_counter_ns()
            loss, grad, aux = super().vmap_value_and_grad_aux(x, *args, **kwargs)
            if hasattr(self, '_research_capture'):
                self._research_capture.record['gradient_wrapper_ns'] += time.perf_counter_ns() - started
                self._research_capture.observe(self, x, loss, grad, aux)
            return loss, grad, aux

        def start_logging(self, *args, **kwargs):
            if self.eval_count != 0:
                raise ValueError('preclock evaluations')
            value = super().start_logging(*args, **kwargs)
            frozen(directory / 'scored-start.json', dict(source=source,
                assignment=case, entry_eval_count=0,
                at=datetime.now(timezone.utc).isoformat()))
            return value

    obj = None
    try:
        obj, _, base = prepare(case['topology_seed'], case['optimizer_seed'],
            case['proposal_seed'], SECONDS, objective_factory=LoggedObjective)
        require_base(index, base)
        reference = root / 'package/assets/rank4_compatible.py'
        if case['method'] == 'S':
            from lab.cma_population.policy import build
            alg = build(reference, 'S', directory, row, case['proposal_seed'])
        else:
            from lab.followup_wave.power_redistribution import build
            alg = build(reference, directory, row, case['proposal_seed'])
        obj._research_capture = Capture(directory, row)
        row.update(identity=base, public_bounds=np.asarray(obj.bounds).tolist(),
            corpus=corpus_probe(obj, SimpleNamespace(module=alg.module)),
            entry_eval_count=int(obj.eval_count),
            graph_equivalence_closure_verified=False)
        prior = json.loads((root / 'repo/lab/next_search/prior.json').read_text())
        topology = obj.problem_spec['params']['topology']
        if base['base_hash'] in prior['base_hashes'] or topology in prior['topologies']:
            raise ValueError('reserved topology/base collides with frozen history')
        frozen(directory / 'pre-evaluation.json', row)
        alg.optimize(obj, random_seed=case['optimizer_seed'])
        from lab.public_reference.phases import mechanism_failures
        if mechanism_failures(alg.phase_log):
            raise ValueError('algorithm phase failure')
        row.update(phase_log=alg.phase_log,
            correction_age=alg.correction_age.report())
        trace = curve(obj)
        frozen(directory / 'curve.json', trace)
        best = feasible_best(trace, SECONDS)
        if (best is None or trace[-1]['seconds'] < SECONDS - 30 or
                not SECONDS <= obj.time_elapsed <= SECONDS + 30):
            raise ValueError('incomplete feasible arm')
        row.update(status='success', loss=best, eval_count=int(obj.eval_count),
            scored_seconds=float(obj.time_elapsed))
    except BaseException:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        if obj is not None and not (directory / 'curve.json').exists():
            frozen(directory / 'curve.json', curve(obj))
        row['files'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
            for p in directory.iterdir() if p.is_file()}
        row['ended_at'] = datetime.now(timezone.utc).isoformat()
        save_result(directory, row)
    from .validate import validated
    validated(directory, source, index, receipt=False)
    frozen(directory / 'validated.json', dict(source=source, assignment=case,
        result_sha256=hashlib.sha256((directory / 'result.json').read_bytes()).hexdigest()))
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    run(**vars(parser.parse_args()))

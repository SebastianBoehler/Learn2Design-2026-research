"""Execute one registered followup-wave policy against the charged Objective clock."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import time
import traceback
from types import SimpleNamespace

import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.runtime_provenance import collect_runtime_provenance
from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2
from lab.parallel_context import prepare
from lab.public_panel.context import corpus_probe
from lab.public_panel.evidence import runtime_gate
from .protocol import assignment, require_base, feasible_best, PILOT_SECONDS, SECONDS
from .aux_capture import Capture


def curve(obj):
    return [dict(seconds=float(t),
        losses=[float(x) if np.isfinite(x) else None for x in np.asarray(loss).reshape(-1)],
        feasible=np.asarray(flag).astype(bool).reshape(-1).tolist())
        for t, loss, flag in zip(obj.time_steps, obj.loss_history,
                                 obj.is_feasible_history, strict=True)]


def policy(method):
    from . import faithful_donor, fixed_u, native_n, portfolio, power_redistribution
    return {'FAITHFUL_DONOR': faithful_donor, 'PORTFOLIO': portfolio,
            'FIXED_U': fixed_u, 'NATIVE_N': native_n,
            'POWER_REDISTRIBUTION': power_redistribution}[method]


def run(root, index, pilot=False):
    from .bootstrap import prepare as setup
    source = setup(root)
    sys.path.insert(0, str(root / 'dependencies'))
    from dfbench import Objective

    case = assignment(index, pilot=pilot)
    allocation = ('pilot' if pilot else 'arm') + f'-{index}'
    ident = json.loads((root / allocation / 'identity.json').read_text())
    expected = dict(source_sha256=source, job_id=os.environ['SLURM_JOB_ID'],
                    cluster='galvani', user='gfh527', account='gehler')
    if any(ident[k] != v for k, v in expected.items()):
        raise ValueError('allocation identity differs')
    directory = root / ('pilots' if pilot else 'arms') / str(index)
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    row = dict(source=source, assignment=case, allocation=ident, runtime=runtime,
               full_runtime=collect_runtime_provenance_v2(), method=case['method'],
               horizon='mechanics2400' if pilot else 'full14400',
               reused_development_case=True)

    class LoggedObjective(Objective):
        def vmap_value_and_grad_aux(self, x, *args, **kwargs):
            started = time.perf_counter_ns()
            loss, grad, aux = super().vmap_value_and_grad_aux(x, *args, **kwargs)
            if hasattr(self, '_research_capture'):
                self._research_capture.record['gradient_wrapper_ns'] += time.perf_counter_ns() - started
                self._research_capture.observe(self, x, loss, grad, aux)
            return loss, grad, aux

        @property
        def budget_exceeded(self):
            return super().budget_exceeded or (pilot and self.time_elapsed >= PILOT_SECONDS)

        def start_logging(self, *args, **kwargs):
            if self.eval_count != 0:
                raise ValueError('preclock evaluations')
            value = super().start_logging(*args, **kwargs)
            frozen(directory / 'scored-start.json', dict(source=source, assignment=case,
                entry_eval_count=0, at=datetime.now(timezone.utc).isoformat()))
            return value

    obj = None
    audit = None
    try:
        obj, _, base = prepare(case['topology_seed'], case['optimizer_seed'],
            case['proposal_seed'], SECONDS, objective_factory=LoggedObjective)
        require_base(index, base)
        alg = policy(case['method']).build(root / 'package/assets/rank4_compatible.py',
                                          directory, row, case['proposal_seed'])
        if case['method'] in ('FAITHFUL_DONOR', 'PORTFOLIO'):
            from .telemetry import install
            audit = install(alg, directory, row)
        obj._research_capture = Capture(directory, row)
        row.update(identity=base, public_bounds=np.asarray(obj.bounds).tolist(),
                   corpus=corpus_probe(obj, SimpleNamespace(module=alg.module)),
                   entry_eval_count=int(obj.eval_count),
                   graph_equivalence_closure_verified=False)
        frozen(directory / 'pre-evaluation.json', row)
        alg.optimize(obj, random_seed=case['optimizer_seed'])
        from lab.public_reference.phases import mechanism_failures
        if mechanism_failures(alg.phase_log):
            raise ValueError('algorithm phase failure')
        row.update(phase_log=alg.phase_log, correction_age=alg.correction_age.report())
        trace = curve(obj)
        frozen(directory / 'curve.json', trace)
        target = PILOT_SECONDS if pilot else SECONDS
        best = feasible_best(trace, target)
        if (best is None or trace[-1]['seconds'] < target - 30 or
                not target <= obj.time_elapsed <= target + 30):
            raise ValueError('incomplete feasible arm')
        row.update(status='success', loss=best, eval_count=int(obj.eval_count),
                   scored_seconds=float(obj.time_elapsed))
    except BaseException:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        if audit is not None:
            audit.finish()
        if obj is not None and not (directory / 'curve.json').exists():
            frozen(directory / 'curve.json', curve(obj))
        row['files'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in directory.iterdir() if p.is_file()}
        row['ended_at'] = datetime.now(timezone.utc).isoformat()
        frozen(directory / 'result.json', row)
    from .validate import validated
    validated(directory, source, index, pilot=pilot, receipt=False)
    frozen(directory / 'validated.json', dict(source=source, assignment=case,
        result_sha256=hashlib.sha256((directory / 'result.json').read_bytes()).hexdigest()))
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True)
    parser.add_argument('--pilot', action='store_true')
    run(**vars(parser.parse_args()))

"""One source-bound nominal four-hour policy or explicitly diagnostic prefix."""
from datetime import datetime, timezone
import hashlib
import json
import os
import time
import traceback
from types import SimpleNamespace

import numpy as np

from lab.campaigns.aux_capture import Capture
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.runtime_provenance import collect_runtime_provenance
from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2
from lab.fresh_panel_fu.bootstrap import prepare as bootstrap
from lab.fresh_panel_fu.worker import curve, finish
from lab.parallel_context import prepare
from lab.public_panel.context import corpus_probe
from lab.public_panel.evidence import runtime_gate
from lab.public_reference.phases import mechanism_failures
from .protocol import SECONDS, assignment, feasible_best, read_decision, require_base


def run(root, index, mechanics=False):
    from dfbench import Objective
    from .algorithm import build
    source = bootstrap(root)
    decision = None if mechanics else read_decision(root, source)
    case = assignment(index, 'coupled' if mechanics else decision['choice'], mechanics)
    key = f'{"mechanics" if mechanics else "arm"}-{index}'
    ident = json.loads((root / key / 'identity.json').read_text())
    expected = dict(source_sha256=source, job_id=os.environ['SLURM_JOB_ID'],
                    cluster='galvani', user='gfh527', account='gehler')
    if any(ident[k] != v for k, v in expected.items()):
        raise ValueError('Overnight allocation identity differs')
    directory = root / 'raw' / key
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    row = dict(source=source, assignment=case, allocation=ident, runtime=runtime,
        full_runtime=collect_runtime_provenance_v2(), method=case['method'],
        horizon='mechanics600' if mechanics else 'full14400',
        nominal_seconds=SECONDS, reused_development_case=case['case_id'].startswith('C'), decision=decision)

    class LoggedObjective(Objective):
        @property
        def budget_exceeded(self):
            return super().budget_exceeded or self.time_elapsed >= case['stop_seconds']

        def vmap_value_and_grad_aux(self, x, *args, **kwargs):
            before = int(self.eval_count)
            started = time.perf_counter_ns()
            loss, grad, aux = super().vmap_value_and_grad_aux(x, *args, **kwargs)
            if hasattr(self, '_research_capture'):
                self._research_capture.record['gradient_wrapper_ns'] += time.perf_counter_ns() - started
                self._research_capture.observe(self, x, loss, grad, aux)
                if int(self.eval_count) > before:
                    self._refinement.observe(self, x, loss, aux, float(self.time_steps[-1]))
            return loss, grad, aux

        def vmap_value_aux(self, x, *args, **kwargs):
            before = int(self.eval_count)
            loss, aux = super().vmap_value_aux(x, *args, **kwargs)
            if hasattr(self, '_refinement') and int(self.eval_count) > before:
                self._refinement.observe(self, x, loss, aux, float(self.time_steps[-1]))
            return loss, aux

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
        require_base(case, base)
        alg = build(root / 'package/assets/rank4_compatible.py', directory, row,
                    case['proposal_seed'], method=case['method'], mechanics=mechanics)
        obj._research_capture = Capture(directory, row)
        row.update(identity=base, public_bounds=np.asarray(obj.bounds).tolist(),
            corpus=corpus_probe(obj, SimpleNamespace(module=alg.module)),
            entry_eval_count=int(obj.eval_count), graph_equivalence_closure_verified=False)
        if row['corpus'] != dict(corpus_overlap=False, canonical_coverage=True,
                                  objective_evaluations=0):
            raise ValueError('donor corpus overlaps measured public case')
        frozen(directory / 'pre-evaluation.json', row)
        alg.optimize(obj, random_seed=case['optimizer_seed'])
        if mechanism_failures(alg.phase_log):
            raise ValueError('optimizer phase failure')
        row.update(phase_log=alg.phase_log, correction_age=alg.correction_age.report())
        trace = curve(obj)
        frozen(directory / 'curve.json', trace)
        stop = case['stop_seconds']
        best = feasible_best([event for event in trace if event['seconds'] <= stop])
        if (best is None or not trace or trace[-1]['seconds'] < stop - 30 or
                not stop <= obj.time_elapsed <= stop + 30):
            raise ValueError('incomplete feasible horizon')
        row.update(status='success', loss=best, eval_count=int(obj.eval_count),
            scored_seconds=float(obj.time_elapsed))
    except BaseException:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        finish(directory, row, obj, None)
    from .validate import validated
    validated(directory, source, case, receipt=False)
    frozen(directory / 'validated.json', dict(source=source, assignment=case,
        result_sha256=hashlib.sha256((directory / 'result.json').read_bytes()).hexdigest()))
    return row

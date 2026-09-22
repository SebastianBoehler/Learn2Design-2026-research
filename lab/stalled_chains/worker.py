"""One complete reference or intervention prefix in a fresh GPU process."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import traceback
import numpy as np
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen

CASES = [(402, 'N'), (402, 'P'), (402, 'S'), (408, 'S'), (408, 'P'), (408, 'N')]


def assignment(index):
    topology, method = CASES[index]
    offset = int(topology == 408)
    return dict(topology_seed=topology, method=method, optimizer_seed=180101+offset,
                proposal_seed=181101+offset, stop_seconds=1800, nominal_seconds=14400)


def run(root, index, case=None):
    from dfbench import Objective
    from lab.probe_allocation.identity import verify
    from lab.campaigns.runtime_provenance import collect_runtime_provenance
    from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2
    from lab.parallel_context import prepare
    from lab.public_panel.context import corpus_probe
    from lab.public_panel.evidence import runtime_gate
    from lab.public_reference.screen_audit import install, verify_arrays
    from lab.public_reference.phases import mechanism_failures
    from .policy import load

    source = verify(root)
    allocation = json.loads((root/'science/identity.json').read_text())
    if (allocation['source_sha256'] != source or allocation['job_id'] != os.environ['SLURM_JOB_ID']
            or allocation['user'] != 'gfh527' or allocation['account'] != 'gehler'
            or allocation['cluster'] != 'galvani'):
        raise ValueError('pilot allocation differs')
    case = assignment(index) if case is None else case
    stop = case['stop_seconds']
    directory = root/'arms'/str(index)
    directory.mkdir(parents=True, exist_ok=False, mode=0o700)
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    row = dict(source=source, assignment=case, allocation=allocation, runtime=runtime,
               full_runtime=collect_runtime_provenance_v2(), method=case['method'],
               cache='fresh process; persistent compilation cache disabled')

    class TimedObjective(Objective):
        @property
        def budget_exceeded(self):
            return super().budget_exceeded or self.time_elapsed >= stop

        def start_logging(self, *args, **kwargs):
            result = super().start_logging(*args, **kwargs)
            frozen(directory/'scored-start.json', dict(at=datetime.now(timezone.utc).isoformat(),
                source=source, assignment=case, entry_eval_count=int(self.eval_count)))
            return result

    algorithm = load(root/'package/assets/rank4_compatible.py', case['method'], directory)
    objective, _, base = prepare(case['topology_seed'], case['optimizer_seed'],
        case['proposal_seed'], 14400, objective_factory=TimedObjective)
    row.update(identity=base, algorithm_source=algorithm.module.source_fork,
               corpus=corpus_probe(objective, algorithm), entry_eval_count=int(objective.eval_count))
    frozen(directory/'pre-evaluation.json', row)
    output = directory/'result.json'
    install(algorithm, output, row)
    try:
        algorithm.optimize(objective, random_seed=case['optimizer_seed'])
        if mechanism_failures(algorithm.phase_log):
            raise ValueError('native phase failure')
        trace = [dict(seconds=float(t), losses=[float(x) if np.isfinite(x) else None
                    for x in np.asarray(loss).reshape(-1)],
                    feasible=np.asarray(feasible).astype(bool).reshape(-1).tolist())
            for t, loss, feasible in zip(objective.time_steps, objective.loss_history,
                                          objective.is_feasible_history, strict=True)]
        frozen(directory/'curve.json', trace)
        best = min((loss for item in trace if item['seconds'] <= stop
            for loss, feasible in zip(item['losses'], item['feasible'], strict=True)
            if feasible and loss is not None), default=None)
        if (best is None or not stop <= objective.time_elapsed <= stop+30
                or trace[-1]['seconds'] < stop-30 or algorithm.stall_probe.decision is None):
            raise ValueError('incomplete prefix or decision coverage')
        row.update(status='success', loss=best, scored_seconds=float(objective.time_elapsed),
            eval_count=int(objective.eval_count), phase_log=algorithm.phase_log,
            correction_age=algorithm.correction_age.report(), intervention=algorithm.stall_probe.decision,
            followup=algorithm.stall_probe.followup,
            screen_validation=verify_arrays(row, output, row['algorithm_source']['original_sha256']))
        if (row['screen_audit']['screens'][0]['arrays']['candidates']['shape'][0] != 1024
                or row['screen_audit']['selected_starts']['arrays']['candidates']['shape'][0] != 16):
            raise ValueError('incomplete native recipe')
    except BaseException:
        row.update(status='failed', error=traceback.format_exc())
        raise
    finally:
        row['files'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in directory.iterdir() if p.is_file()}
        row['ended_at'] = datetime.now(timezone.utc).isoformat()
        frozen(output, row)
    frozen(directory/'validated.json', dict(source=source, loss=best,
        result_sha256=hashlib.sha256(output.read_bytes()).hexdigest(), assignment=case))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--index', type=int, required=True, choices=range(6))
    args = parser.parse_args()
    run(args.root, args.index)

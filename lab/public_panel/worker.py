"""An exiting zero-evaluation probe or one exact submission213 prefix."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import time
import traceback
import numpy as np
from dfbench import Objective
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.campaigns.runtime_provenance import collect_runtime_provenance
from lab.campaigns.gpu_process_gate import require_gpu_free_processes
from lab.public_reference.screen_audit import install, verify_arrays
from .context import prepare, load_entry, corpus_probe, require_base
from .evidence import runtime_gate, validate_result
from .identity import require_source
from .protocol import assignment, admission, NOMINAL_SECONDS, STOP_SECONDS, ZIP_SHA


class PrefixObjective(Objective):
    @property
    def budget_exceeded(self):
        return super().budget_exceeded or self.time_elapsed >= STOP_SECONDS


def trace(obj):
    return [dict(seconds=float(t),
        losses=[float(x) if np.isfinite(x) else None for x in np.asarray(loss).reshape(-1)],
        feasible=[bool(x) for x in np.asarray(feasible).reshape(-1)])
        for loss,feasible,t in zip(obj.loss_history,obj.is_feasible_history,obj.time_steps,strict=True)]


def run(root, lane, index, source, probe_only=False):
    from .runner import require_job, wait_for, require_environment
    require_environment()
    require_source(source)
    require_job(root, lane, source)
    admission(index)
    case = assignment(lane,index)
    directory = root/'blocks'/str(index)/lane
    directory.mkdir(parents=True, exist_ok=True)
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    algo = load_entry(directory/('probe-package' if probe_only else 'scored-package'))
    row = dict(source=source, zip_sha256=ZIP_SHA, lane=lane, index=index, assignment=case,
        runtime=runtime, job_id=os.environ['SLURM_JOB_ID'],
        scheduler={k:v for k,v in os.environ.items() if k.startswith('SLURM_')},
        cache_environment={k:os.environ.get(k) for k in
            ('JAX_ENABLE_COMPILATION_CACHE','PYTHONDONTWRITEBYTECODE')},
        algorithm_source=algo.module.source_fork,
        nominal_seconds=NOMINAL_SECONDS, stop_seconds=STOP_SECONDS)

    class TimedObjective(PrefixObjective):
        def start_logging(self, *args, **kwargs):
            admission(index)
            row['scoring_started_at'] = datetime.now(timezone.utc).isoformat()
            result = super().start_logging(*args, **kwargs)
            frozen(directory/'scored-start.json', {k:row[k] for k in
                ('source','lane','index','assignment','job_id','scoring_started_at')})
            return result

    obj, _, identity = prepare(case['official_run'], TimedObjective)
    frozen(directory/('probe-reconstruction.json' if probe_only else 'scored-reconstruction.json'),
        dict(row,identity=identity,entry_eval_count=int(obj.eval_count)))
    require_base(case['official_run'], identity)
    row.update(identity=identity, entry_eval_count=int(obj.eval_count))
    if probe_only:
        from lab.reset_age.mixed_benchmark import numerical_probe
        row.update(corpus_probe(obj,algo), numerical_probe=numerical_probe(), probe_pid=os.getpid())
        frozen(directory/'probe.json', row)
        return
    probe = json.loads((directory/'probe.json').read_text())
    if any(probe[k] != row[k] for k in ('source','identity','runtime','zip_sha256','algorithm_source')):
        raise ValueError('scored process differs from exiting probe')
    frozen(directory/'process-gate.json',require_gpu_free_processes((os.getppid(),probe['probe_pid'])))
    row['numerical_probe'] = probe['numerical_probe']
    frozen(directory/'pre-evaluation.json',row)
    output = directory/'result.json'
    install(algo,output,row)
    original = obj._log
    last = time.monotonic()

    def logged(*args, **kwargs):
        nonlocal last
        if 'first_evaluation_sha256' not in row:
            params = args[0] if args else kwargs['params']
            row['first_evaluation_sha256'] = hashlib.sha256(np.asarray(params).tobytes()).hexdigest()
        result = original(*args, **kwargs)
        if time.monotonic()-last >= 60:
            save(directory/'progress.json',dict(row, seconds=float(obj.time_elapsed),
                eval_count=int(obj.eval_count), trace=trace(obj)))
            last = time.monotonic()
        return result

    obj._log = logged
    try:
        algo.optimize(obj,random_seed=case['optimizer_seed'])
        row.update(status='success', scored_seconds=float(obj.time_elapsed),
            eval_count=int(obj.eval_count), trace=trace(obj), phase_log=algo.phase_log,
            correction_age=algo.correction_age.report())
        if any('failed' in str(event).lower() or 'error' in str(event).lower() for event in algo.phase_log):
            raise ValueError('algorithm phase reports failure')
        row['screen_validation'] = verify_arrays(row,output,row['algorithm_source']['original_sha256'])
        if (row['screen_audit']['screens'][0]['arrays']['candidates']['shape'][0] != 1024
                or row['screen_audit']['selected_starts']['arrays']['candidates']['shape'][0] != 16):
            raise ValueError('submitted screening population differs')
        row['validation'] = validate_result(row)
    except BaseException:
        row.update(status='failed', error=traceback.format_exc(),
            scored_seconds=float(obj.time_elapsed), eval_count=int(obj.eval_count), trace=trace(obj))
        raise
    finally:
        frozen(output,row)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--lane',choices=('a','b'),required=True)
    parser.add_argument('--index',type=int,required=True)
    parser.add_argument('--source',required=True)
    parser.add_argument('--probe-only',action='store_true')
    run(**vars(parser.parse_args()))

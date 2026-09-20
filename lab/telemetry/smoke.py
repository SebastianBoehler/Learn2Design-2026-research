"""Bounded real-evaluator recorder check, intended for one scheduled GPU."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import traceback

import numpy as np

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.telemetry.replay import read_trajectory

SETTINGS = dict(n_chains=8, n_transplant=0, screen_pool=0, screen_diverse=0,
                chunk_size=8, select_fracs=(.25, .5), select_rule='current',
                kick_patience_prog=0., kick_schedule=(.65,), kick_mode='elite',
                kick_max_prog=.8, kick_diverse=False, kick_protect_prog=0.,
                deme2_frac=0., deme2_kick_schedule=(), resume_prog_fix=False)


def verify_source(root):
    manifest = json.loads((root / 'manifest.json').read_text())
    for name, digest in manifest.items():
        if hashlib.sha256((root / 'repo' / name).read_bytes()).hexdigest() != digest:
            raise ValueError('source drift: ' + name)
    return hashlib.sha256(json.dumps(manifest, sort_keys=True).encode()).hexdigest()


def validate_history(replay, objective):
    losses = np.concatenate([np.asarray(x).reshape(-1) for x in objective.loss_history])
    flags = np.concatenate([np.asarray(x).reshape(-1) for x in objective.is_feasible_history])
    for frame in replay['frames']:
        indices = np.asarray(frame['evaluation_ids']) - 1
        saved = np.array([np.nan if x is None else x for x in frame['losses']])
        np.testing.assert_allclose(saved, losses[indices], rtol=0, atol=0, equal_nan=True)
        np.testing.assert_array_equal(frame['feasible'], flags[indices])
    reasons = {r['reason'] for r in replay['events'] if r['kind'] == 'replacement'}
    if (len(replay['frames']) < 3 or not {'selection', 'elite_hop'} <= reasons
            or not any(r['kind'] == 'reset' for r in replay['events'])
            or replay['terminal']['status'] != 'complete'):
        raise ValueError('required smoke coverage missing')
    return dict(frames=len(replay['frames']), events=len(replay['events']),
                recorded_evaluations=sum(len(f['evaluation_ids']) for f in replay['frames']),
                history_evaluations=len(losses), gaps=len(replay['gaps']),
                recorder_seconds=replay['terminal']['recorder_seconds'])


def run(root):
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2
    from lab.public_panel.evidence import runtime_gate
    from lab.reset_age.algorithm import FreshAlgorithm
    from lab.reset_age.patch import load, source_text
    from lab.telemetry.native import record_native

    source = verify_source(root)
    output = root / 'recorder'
    identity = json.loads((output / 'identity.json').read_text())
    if (identity['source_sha256'] != source or identity['job_id'] != os.environ['SLURM_JOB_ID']
            or identity['cluster'] != 'galvani' or identity['user'] != 'gfh527'):
        raise ValueError('allocation identity mismatch')
    runtime = collect_runtime_provenance_v2()
    # The existing gate uses the v1 schema; its identity/accelerator rules apply here.
    from lab.campaigns.runtime_provenance import collect_runtime_provenance
    runtime_gate(collect_runtime_provenance())
    asset = root / 'repo/run_data/exp092/reference/rank4_compatible.py'
    algorithm = FreshAlgorithm(load(asset, False))
    algorithm.inner = algorithm.module.ParallelAdamSubmission(**SETTINGS)
    probe = dict(source_sha256=source, allocation=identity, runtime=runtime,
                 topology_seed=402, optimizer_seed=130101, settings=SETTINGS,
                 expected_base_hash='b4e363f01ba02ae7b09c9f152252bc00d88b645b72bca4e196ab23ee5416fdde',
                 algorithm_source=algorithm.module.source_fork,
                 slurm_environment={k: v for k, v in os.environ.items() if k.startswith('SLURM_')},
                 cache='fresh process; persistent compilation cache disabled',
                 started_at=datetime.now(timezone.utc).isoformat())
    frozen(output / 'pre-evaluation.json', probe)

    class SmokeObjective(Objective):
        def start_logging(self, *args, **kwargs):
            result = super().start_logging(*args, **kwargs)
            frozen(output / 'scored-start.json', dict(at=datetime.now(timezone.utc).isoformat(),
                warmup_complete=True, entry_eval_count=int(self.eval_count)))
            return result

    objective = SmokeObjective(UIFOProblem(topology_seed=402), max_time=120,
        save=['batched_loss', 'batched_is_feasible'], verbose=0)
    result = dict(status='failed', source_sha256=source, job_id=identity['job_id'])
    try:
        with record_native(algorithm, objective, source_text(asset.read_text(), False),
                output / 'trajectory.jsonl', dict(source_sha256=source,
                    topology_seed=402, optimizer_seed=130101, settings=SETTINGS)):
            algorithm.optimize(objective, random_seed=130101)
        replay = read_trajectory((output / 'trajectory.jsonl').read_bytes())
        if replay['identity']['base_hash'] != probe['expected_base_hash']:
            raise ValueError('public reused topology base differs')
        result.update(validation=validate_history(replay, objective), status='success',
                      scored_seconds=float(objective.time_elapsed), phase_log=algorithm.phase_log)
    except BaseException:
        result['error'] = traceback.format_exc()
        raise
    finally:
        trace = [dict(seconds=float(t), losses=[float(x) if np.isfinite(x) else None
                    for x in np.asarray(loss).reshape(-1)], feasible=np.asarray(flag).astype(bool).reshape(-1).tolist())
                 for t, loss, flag in zip(objective.time_steps, objective.loss_history,
                                         objective.is_feasible_history, strict=True)]
        frozen(output / 'curve.json', trace)
        result['files'] = {name: hashlib.sha256((output / name).read_bytes()).hexdigest()
            for name in ('trajectory.jsonl', 'pre-evaluation.json', 'scored-start.json', 'curve.json')
            if (output / name).exists()}
        result['ended_at'] = datetime.now(timezone.utc).isoformat()
        frozen(output / 'result.json', result)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    run(parser.parse_args().root)

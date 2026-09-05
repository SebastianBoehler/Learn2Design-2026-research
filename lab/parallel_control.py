"""Run the exact submitted control with the future comparison's trace schema."""
import hashlib
import math
import time
from types import ModuleType
import numpy as np
from lab.scalar_trace import capture
from lab.parallel_identity import CONTROL_SHA256


def optimize(objective, initial, optimizer_seed, control_path, persist):
    source = control_path.read_bytes()
    if hashlib.sha256(source).hexdigest() != CONTROL_SHA256:
        raise ValueError('submitted control source mismatch')
    module = ModuleType('frozen_submission_control')
    module.__file__ = str(control_path)
    exec(compile(source, str(control_path), 'exec'), module.__dict__)
    if objective.eval_count != 0:
        raise ValueError('control requires a fresh Objective')
    started = time.monotonic()
    with capture(objective, persist) as trace:
        module.MyAlgorithm().optimize(objective, init_params=initial, random_seed=optimizer_seed)
    best = min((event['losses'][0] for event in trace if event['feasible'][0]), default=None)
    if best is None or not math.isfinite(best):
        raise ValueError('control has no feasible result')
    if len(trace) != objective.eval_count:
        raise ValueError('control trace count mismatch')
    return {'trace': trace, 'eval_count': objective.eval_count,
            'scored_seconds': float(objective.time_elapsed), 'chain_best': [best],
            'optimizer_wall_seconds': time.monotonic() - started,
            'initial_sha256': hashlib.sha256(np.asarray(initial).tobytes()).hexdigest(),
            'control_sha256': CONTROL_SHA256}

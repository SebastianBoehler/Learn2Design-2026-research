"""Reuse the frozen N screen, then execute the distinct retained-state B policy."""
import hashlib
from pathlib import Path
from types import ModuleType

from dfbench import OptimizationAlgorithm, AlgorithmType
import jax
import numpy as np


def fork_text(original):
    from lab.reset_age.patch import source_text
    source = source_text(original, corrected=False)
    first = '            if self.screen_diverse > B:\n'
    last = '            X = jnp.asarray(C[keep])\n'
    if source.count(first) != 1 or source.count(last) != 1:
        raise ValueError('B native selection anchors differ')
    start, end = source.index(first), source.index(last)
    selection = ('            from lab.final_round_b.selection import select_starts\n'
        '            keep = select_starts(C, merits, fps, obj.bounds,\n'
        '                                 self.screen_diverse, self.screen_fp)\n'
        '            self.b_selected_pool_ids = keep.copy()\n')
    source = source[:start] + selection + source[end:]
    anchor = '\n        m = jnp.zeros_like(X)\n'
    if source.count(anchor) != 1:
        raise ValueError('B native main-loop anchor differs')
    return source.replace(anchor,
        '\n        from lab.final_round_b.engine import run\n'
        '        self.b_screen_end_seconds = float(obj.time_elapsed)\n'
        '        return run(self, obj, X, cs, random_seed)\n' + anchor, 1)


def load(path):
    path = Path(path)
    original = path.read_text()
    source = fork_text(original)
    module = ModuleType('final_round_retained_state_B')
    module.__file__ = str(path)
    exec(compile(source, str(path)+':B', 'exec'), module.__dict__)
    module.source_fork = dict(original_sha256=hashlib.sha256(original.encode()).hexdigest(),
        fork_sha256=hashlib.sha256(source.encode()).hexdigest(), method='B',
        initial_pool=1024, retained_states=32, active_states=16,
        native_selection_kicks=False, perchain_active_update_age=True)
    return Algorithm(module)


class Algorithm(OptimizationAlgorithm):
    algorithm_type = AlgorithmType.GRADIENT_BASED
    algorithm_str = 'retained_state_breadth_depth_adam'

    def __init__(self, module):
        jax.config.update('jax_enable_x64', True)
        self.module = module
        self.inner = module.ParallelAdamSubmission()
        self.qualification = False
        self.evidence_directory = None

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def set_evidence_directory(self, directory):
        self.evidence_directory = Path(directory)

    def set_qualification_mode(self):
        self.qualification = True

    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs or self.inner._resume_from:
            raise ValueError('B has no cross-run resume or unregistered overrides')
        self.inner = self.module.ParallelAdamSubmission()
        self.inner.chunk_size = 8
        self.inner.b_qualification = self.qualification
        self.inner.b_controller_horizon = 600. if self.qualification else 14400.
        self.inner.b_directory = self.evidence_directory
        self.inner.b_source_fork = self.module.source_fork
        self.inner.b_failures = []
        screen = self.inner._screen_once

        def observed_screen(obj, *args, **kw):
            before = obj.log_call_count
            result = screen(obj, *args, **kw)
            times = np.asarray(obj.time_steps[before:])
            losses = obj.loss_history[before:]
            feasible = obj.is_feasible_history[before:]
            if len(times) != len(losses) or len(times) != len(feasible):
                raise ValueError('B initial screen observations are incomplete')
            self.inner.b_screen_loss = np.concatenate([np.asarray(v).reshape(-1) for v in losses])
            self.inner.b_screen_feasible = np.concatenate([np.asarray(v).reshape(-1) for v in feasible])
            self.inner.b_screen_times = np.concatenate([np.full(np.asarray(v).size, t)
                for v, t in zip(losses, times, strict=True)])
            self.inner.b_screen_candidates = np.asarray(result[0]).copy()
            self.inner.b_screen_merits = np.asarray(result[1]).copy()
            if any(len(value) != 1024 for value in (self.inner.b_screen_loss,
                    self.inner.b_screen_feasible, self.inner.b_screen_times)):
                raise ValueError('B requires1024 admitted initial screen evaluations')
            return result

        self.inner._screen_once = observed_screen
        try:
            return self.inner.optimize(objective, init_params=init_params, random_seed=random_seed)
        except Exception as error:
            self.inner.b_failures.append(f'{type(error).__name__}: {error}')
            raise

    def get_execution_evidence(self):
        inner = self.inner
        state, schedule = getattr(inner, 'b_state', None), getattr(inner, 'b_schedule', None)
        complete = (state is not None and schedule is not None and
                    np.all(state.count > 0) and schedule.epochs_entered == list(range(8)))
        return dict(method='B', qualification=self.qualification,
            controller_horizon_seconds=600. if self.qualification else 14400.,
            global_schedule='actual Objective elapsed seconds /14400',
            mechanism_executed=bool(complete), failures=getattr(inner, 'b_failures', []),
            chain_update_counts=[] if state is None else state.count.tolist(),
            active_wall_seconds=[] if state is None else state.active_seconds.tolist(),
            epochs_entered=[] if schedule is None else list(schedule.epochs_entered),
            protected_ids=[] if schedule is None else schedule.protected.tolist(),
            events=[] if schedule is None else list(schedule.events),
            checkpoint_seconds=float(getattr(inner, 'b_checkpoint_seconds', 0.)),
            checkpoint_sha256=getattr(inner, 'b_checkpoint_sha256', None))

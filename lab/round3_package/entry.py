"""Uniform initial refinement followed by attributed mixed-clock parallel Adam."""
from pathlib import Path as _Path

import dfbench as _dfbench
from jax import config as _jax_config
from lab.probe_allocation.variants import load as _load
from lab.public_reference.phases import mechanism_failures as _mechanism_failures

METHOD = 'R'


class MyAlgorithm(_dfbench.OptimizationAlgorithm):
    algorithm_type = _dfbench.AlgorithmType.GRADIENT_BASED
    algorithm_str = {'S': 'mixed_clock_adam', 'N': 'native_clock_adam',
                     'R': 'uniform_initial_refinement_mixed_clock_adam'}[METHOD]

    def __init__(self):
        _jax_config.update('jax_enable_x64', True)
        self.algorithm = _load(_Path(__file__).resolve().parent / 'assets/rank4_compatible.py', METHOD)

    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        result = self.algorithm.optimize(objective, init_params=init_params,
                                         random_seed=random_seed, **kwargs)
        failures = _mechanism_failures(self.algorithm.phase_log)
        if failures:
            raise RuntimeError('Declared optimizer phases failed: ' + '; '.join(failures))
        return result

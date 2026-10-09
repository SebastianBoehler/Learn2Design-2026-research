"""Fresh native state on every Objective call, shared by both comparison arms."""
from dfbench import OptimizationAlgorithm, AlgorithmType


class FreshAlgorithm(OptimizationAlgorithm):
    algorithm_type = AlgorithmType.GRADIENT_BASED
    algorithm_str = 'attributed_parallel_adam_correction_age'

    def __init__(self, module):
        self.module = module
        self.inner = module.ParallelAdamSubmission()
        self.used = False

    def __getattr__(self, name):
        return getattr(self.inner, name)

    def __setattr__(self, name, value):
        if name in ('_screen_once', '_chunked_vg_aux'):
            setattr(self.inner, name, value)
        else:
            object.__setattr__(self, name, value)

    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs:
            raise ValueError('unregistered optimizer overrides or resume')
        if self.used:
            self.inner = self.module.ParallelAdamSubmission()
        self.used = True
        if self.inner._resume_from:
            raise ValueError('reset-age campaign forbids resume')
        return self.inner.optimize(objective, init_params=init_params, random_seed=random_seed)

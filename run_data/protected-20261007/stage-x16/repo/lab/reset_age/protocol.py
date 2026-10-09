"""Approved, bounded correction-age contrasts; stage identities are not interchangeable."""
import json
from pathlib import Path
from lab.public_reference import protocol as native

STAGES = ('diagnostic', 'development', 'confirmation', 'mixed-development', 'submission-comparison')
METHODS = ('rank4', 'rank4_reset_age')
DEADLINE = '2026-09-11T07:00:00+02:00'


class Contract:
    GPU, EVALUATOR = native.GPU, native.EVALUATOR
    RANK4_METHODS = METHODS
    NOMINAL_SECONDS = 14400

    def __init__(self, stage):
        if stage not in STAGES:
            raise ValueError('unregistered reset-age stage')
        self.stage = stage
        self.methods = ('rank4', 'rank4_mixed_age') if stage == 'mixed-development' else METHODS
        if stage == 'submission-comparison':
            self.methods = ('control', 'rank4_mixed_age')
        self.RANK4_METHODS = tuple(m for m in self.methods if m != 'control')
        self.SECONDS = 5400 if stage == 'diagnostic' else 14400
        self.TOPOLOGIES = {'diagnostic': (383, 384), 'development': (385, 386),
                          'confirmation': tuple(range(1000001, 1000006)),
                          'mixed-development': (387, 388), 'submission-comparison': (393, 394)}[stage]
        self.FRESH_BASES = {int(k): v for k, v in json.loads(
            Path(__file__).with_name('bases.json').read_text()).items()}

    def seeds(self, topology):
        if topology not in self.TOPOLOGIES:
            raise ValueError('unregistered stage/topology')
        index = self.TOPOLOGIES.index(topology)
        first = {'diagnostic': (92301, 92401), 'development': (92109, 92209),
                 'confirmation': (93101, 93201),
                 'mixed-development': (93301, 93401), 'submission-comparison': (93901, 94001)}[self.stage]
        return first[0]+index, first[1]+index

    def allowed_methods(self, topology):
        self.seeds(topology)
        return self.methods

    def run_methods(self, topology, method=None, *legacy_modes):
        self.seeds(topology)
        if any(legacy_modes) or (method is not None and method not in self.methods):
            raise ValueError('conflicting reset-age campaign mode')
        if method is not None:
            if self.stage != 'confirmation':
                raise ValueError('development requires a complete paired allocation')
            return (method,)
        if self.stage == 'confirmation':
            raise ValueError('confirmation requires an explicit lane method')
        return self.methods[::-1] if self.TOPOLOGIES.index(topology) == 0 else self.methods


def correction_policy(method):
    return {'rank4': False, 'rank4_reset_age': True, 'rank4_mixed_age': 'mixed'}[method]


def contract(stage):
    return native if stage is None else Contract(stage)

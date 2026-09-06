from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import numpy as np
import pytest
from lab.branching import protocol
from lab.branching.optimizer import optimize, branches
from lab.branching.analysis import validate, matrix_hash
from lab.branching.mlcloud_plan import prepare_plan


class Clock:
    max_time = 10

    def __init__(self):
        self.eval_count = 0
        self.time_elapsed = 0
        self.time_steps = []
        self.budget_exceeded = False

    def warmup_vmap_value_and_grad_aux(self, batch_size):
        self.n = batch_size

    def start_logging(self):
        pass

    def vmap_value_and_grad_aux(self, params):
        if self.time_elapsed == 8:
            self.time_elapsed = 10.1
            self.budget_exceeded = True
            return np.full(self.n, np.nan), np.full_like(params, np.nan), {'is_feasible': [False]*self.n}
        self.eval_count += self.n
        self.time_elapsed += 2
        self.time_steps = [self.time_elapsed]
        return np.sum(params**2, axis=1), 2*params, {'is_feasible': [True]*self.n}


def pair(monkeypatch):
    monkeypatch.setattr(protocol, 'PREFIX_SECONDS', 10)
    monkeypatch.setattr(protocol, 'TAIL_SECONDS', 10)
    prefix = optimize(Clock(), [[2., 3.]], lambda r: None)
    phases = {'prefix': prefix}
    for arm in protocol.arms(376):
        n = 4
        phases[arm] = optimize(Clock(), [[0., 0.]] * n, lambda r: None,
                               inherited=prefix['best'], branch_seed=91301, wide=arm == 'wide')
    identity = dict(topology_seed=376, optimizer_seed=91101, proposal_seed=91201,
                    fork_fingerprints=[matrix_hash([[2., 3.]])] + [matrix_hash([[0., 0.]])] * 3)
    return dict(topology=376, source='frozen', status='success', runtime={}, identity=identity,
                parent_gate={'gpu_context_absent': True},
                branches=phases['local']['initial_params'], phases=phases)


def test_identical_start_then_adaptation_with_counted_expiry(monkeypatch):
    row = pair(monkeypatch)
    phases = row['phases']
    assert phases['local']['initial_params'][0] == phases['wide']['initial_params'][0]
    assert phases['local']['initial_sha256'] != phases['wide']['initial_sha256']
    assert phases['local']['eval_count'] == 16
    assert phases['wide']['eval_count'] == 16
    result = validate(row, {'runtime': {}, 'identities': {'376': row['identity']}}, 'frozen')
    assert result['local_loss'] <= result['prefix_loss']
    assert result['wide_loss'] <= result['prefix_loss']


@pytest.mark.parametrize('mutation', ['count', 'fork', 'reset', 'runtime', 'seed', 'clock'])
def test_validator_rejects_corrupted_pair(monkeypatch, mutation):
    row = pair(monkeypatch)
    probe = deepcopy({'runtime': {}, 'identities': {'376': row['identity']}})
    if mutation == 'count': row['phases']['local']['eval_count'] += 1
    if mutation == 'fork': row['branches'][1][0] += 1
    if mutation == 'reset': row['phases']['wide']['resets'] = []
    if mutation == 'runtime': row['runtime'] = {'changed': True}
    if mutation == 'seed': row['identity']['optimizer_seed'] += 1
    if mutation == 'clock': row['phases']['local']['scored_seconds'] = 9
    with pytest.raises(ValueError):
        validate(row, probe, 'frozen')


def test_two_hour_plan_and_gpu_free_parent(tmp_path):
    spec = prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp091-test'),
                        'exp091-test', 'a'*64)
    assert spec.gpus == 1 and spec.time_limit == '02:00:00'
    subprocess.run([sys.executable, '-c',
        'import sys; import lab.branching.runner; assert "jax" not in sys.modules'], check=True)


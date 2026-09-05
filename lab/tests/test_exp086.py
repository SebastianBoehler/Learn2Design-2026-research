from copy import deepcopy
from pathlib import Path
import subprocess
import sys
import numpy as np
import pytest
from lab.experiments.exp086 import protocol
from lab.experiments.exp086.optimizer import optimize, branches
from lab.experiments.exp086.analysis import validate, matrix_hash
from lab.experiments.exp086.mlcloud_plan import prepare_plan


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
    prefix = optimize(Clock(), [[2., 3.]], [0.], 1, lambda r: None)
    initial = branches(prefix['best']['params'], 2)
    phases = {'prefix': prefix}
    for arm in protocol.arms(370):
        phases[arm] = optimize(Clock(), initial, protocol.NOISE_SIGMAS if arm == 'annealed' else [0.]*4,
                               3, lambda r: None, inherited=prefix['best'])
    return dict(topology=370, source='frozen', status='success', runtime={}, identity={},
                parent_gate={'gpu_context_absent': True}, branches=initial.tolist(), phases=phases)


def test_matched_fork_and_noise_leave_cold_chain_unchanged(monkeypatch):
    row = pair(monkeypatch)
    phases = row['phases']
    for a,b in zip(phases['plain']['trace'], phases['annealed']['trace']):
        assert a['losses'][0] == b['losses'][0]
    assert phases['plain']['trace'] != phases['annealed']['trace']
    assert phases['plain']['initial_sha256'] == matrix_hash(row['branches'])
    assert phases['plain']['eval_count'] == 16
    assert [r['fraction'] for r in phases['plain']['resets']] == [.2,.6]
    result = validate(row, {'runtime':{},'identities':{'370':{}}}, 'frozen')
    assert result['plain_loss'] <= result['prefix_loss']


@pytest.mark.parametrize('mutation', ['count','fork','noise','runtime'])
def test_validator_rejects_corrupted_pair(monkeypatch, mutation):
    row = deepcopy(pair(monkeypatch))
    if mutation == 'count': row['phases']['plain']['eval_count'] += 1
    if mutation == 'fork': row['branches'][1][0] += 1
    if mutation == 'noise': row['phases']['annealed']['noise_sigmas'] = [0.]*4
    if mutation == 'runtime': row['runtime'] = {'changed':True}
    with pytest.raises(ValueError):
        validate(row, {'runtime':{},'identities':{'370':{}}}, 'frozen')


def test_two_hour_plan_and_gpu_free_parent(tmp_path):
    spec = prepare_plan(tmp_path, Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp086-test'),
                        'exp086-test', 'a'*64)
    assert spec.gpus == 1 and spec.time_limit == '02:00:00'
    subprocess.run([sys.executable, '-c',
        'import sys; import lab.experiments.exp086.runner; assert "jax" not in sys.modules'], check=True)

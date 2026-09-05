"""Budget admission, independent archives, and bounded scheduling regressions."""
from pathlib import Path
import hashlib
import numpy as np
import jax
import optax
import pytest
from lab.experiments.exp085.optimizer import adam, optimize
from lab.experiments.exp085.analysis import validate
from lab.experiments.exp085 import protocol
from lab.experiments.exp085.mlcloud_plan import prepare_plan


def test_batch_adam_matches_independent_optax_chains():
    with jax.enable_x64(True):
        params = np.array([[1., 3.], [-2., 4.]])
        gradients = np.array([[4., -2.], [-.1, .2]])
        tx = optax.chain(optax.clip_by_global_norm(1.), optax.adam(.2))
        states = [tx.init(p) for p in params]
        expected = params.copy()
        first, second, steps = np.zeros_like(params), np.zeros_like(params), np.zeros(2, dtype=int)
        for _ in range(3):
            params, first, second, steps = adam(params, gradients, first, second, steps)
            for i in range(2):
                update, states[i] = tx.update(gradients[i], states[i], expected[i])
                expected[i] += np.asarray(update)
            np.testing.assert_allclose(params, expected, rtol=1e-12, atol=1e-12)


class Clock:
    eval_count = 0
    time_elapsed = 0
    max_time = 10
    budget_exceeded = False
    time_steps = []

    def warmup_vmap_value_and_grad_aux(self, batch_size):
        self.n = batch_size

    def start_logging(self):
        pass

    def vmap_value_and_grad_aux(self, params):
        if self.time_elapsed == 8:
            self.budget_exceeded = True
            self.time_elapsed = 10.1
            return np.full(self.n, np.nan), np.full_like(params, np.nan), {'is_feasible': [False] * self.n}
        self.eval_count += self.n
        self.time_elapsed += 2
        self.time_steps = [self.time_elapsed]
        return np.sum(params ** 2, axis=1), 2 * params, {'is_feasible': [True] * self.n}


def test_expired_batch_is_excluded_and_resets_keep_chain_archives():
    objective = Clock()
    result = optimize(objective, np.array([[1.], [3.]]))
    assert result['eval_count'] == 8 and len(result['trace']) == 4
    assert [e['fraction'] for e in result['resets']] == [.2, .6]
    assert result['chain_best'][0] != result['chain_best'][1]


def test_profile_validator_rejects_count_mismatch(monkeypatch):
    monkeypatch.setattr(protocol, 'SECONDS', 10)
    result = optimize(Clock(), np.array([[1.], [3.]]))
    row = result | {'task_id': protocol.task_id(350, 2), 'topology': 350, 'size': 2,
                    'source': 'frozen', 'identity': {}, 'budget_seconds': 10,
                    'worker_seconds': 12, 'status': 'success',
                    'parent_gate': {'gpu_context_absent': True}}
    probe = {'identities': {'350': {}}}
    assert validate(row, probe, 'frozen')['evaluations_per_chain'] == 4
    row['eval_count'] += 2
    with pytest.raises(ValueError, match='count'):
        validate(row, probe, 'frozen')


def test_profile_hard_two_hour_cap_and_single_gpu(tmp_path):
    spec = prepare_plan(tmp_path, stage='profile', task_id='exp085-test',
        submission_nonce='exp085-test', remote_root=Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp085-test'), source='a'*64)
    assert spec.gpus == 1 and spec.time_limit == '02:00:00'
    assert hashlib.sha256((tmp_path/'job.sbatch').read_bytes()).hexdigest() == spec.script_sha256
    assert len(protocol.tasks()) * protocol.SECONDS == 3840


def test_orchestrator_import_never_initializes_jax():
    import subprocess, sys
    subprocess.run([sys.executable, '-c',
        "import sys; import lab.experiments.exp085.runner; assert 'jax' not in sys.modules"], check=True)


def test_gpu_process_gate_rejects_retained_parent(monkeypatch):
    from lab.experiments.exp085 import process_gate
    monkeypatch.setattr(process_gate.subprocess, 'check_output', lambda *a, **k: '123\n456\n')
    assert process_gate.require_gpu_free_processes((789, 890))['gpu_context_absent']
    with pytest.raises(RuntimeError, match='still owns'):
        process_gate.require_gpu_free_processes((123, 890))

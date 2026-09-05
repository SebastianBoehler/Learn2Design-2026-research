import json
import numpy as np
import pytest
from lab import parallel_worker as worker


def setup(monkeypatch, tmp_path):
    monkeypatch.setattr(worker, 'fingerprint', lambda: 'frozen')
    monkeypatch.setattr(worker, 'runtime', lambda: {'gpu': 'expected'})
    monkeypatch.setattr(worker, 'require_gpu_free_processes', lambda p: {'gpu_context_absent': True})
    identity = {'optimizer_seed':86101,'arm_initial_sha256':{'parallel4':'initial'}}
    monkeypatch.setattr(worker, 'context', lambda t: (object(), np.zeros((16, 2)), identity))
    probe = tmp_path/'probe.json'
    probe.write_text(json.dumps({'source':'frozen','runtime':{'gpu':'expected'},'probe_pid':12,
                                'identities':{'360':identity}}))
    return probe


def test_progress_binds_identity_and_completed_trace_is_reconstructed(monkeypatch, tmp_path):
    probe = setup(monkeypatch, tmp_path)

    def optimize(obj, initial, persist):
        assert initial.shape == (4, 2)
        trace = [{'seconds':14400, 'losses':[4.,3.,2.,1.], 'feasible':[True]*4}]
        persist({'status':'partial','trace':trace})
        return {'trace':trace,'eval_count':4,'scored_seconds':14400.1,'chain_best':[4.,3.,2.,1.]}

    monkeypatch.setattr(worker, 'parallel', optimize)
    output=tmp_path/'result.json'
    worker.run(output, 'frozen', 360, 'parallel4', probe)
    row=json.loads(output.read_text())
    progress=json.loads(output.with_suffix('.progress.json').read_text())
    assert row['status']=='success' and row['readouts'][-1]['best_feasible_loss']==1.
    assert progress['identity']==row['identity'] and progress['source']=='frozen'


def test_bad_final_incumbent_persists_failure(monkeypatch, tmp_path):
    probe=setup(monkeypatch,tmp_path)
    monkeypatch.setattr(worker,'parallel',lambda *args: {
        'trace':[{'seconds':14400,'losses':[1.]*4,'feasible':[True]*4}],
        'eval_count':4,'scored_seconds':14400.1,'chain_best':[0.]*4})
    output=tmp_path/'result.json'
    with pytest.raises(ValueError,match='incumbent'):
        worker.run(output,'frozen',360,'parallel4',probe)
    assert json.loads(output.read_text())['status']=='failed'

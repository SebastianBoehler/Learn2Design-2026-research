import json
import hashlib
from pathlib import Path
import subprocess
import pytest
from lab import parallel_run as runner


@pytest.mark.parametrize('failure', ['row', 'identity', 'missing'])
def test_failure_scope_and_durable_summary(monkeypatch, tmp_path, failure):
    calls = []
    monkeypatch.setattr(runner, 'require_source', lambda source: None)
    control = tmp_path/'control.py'
    control.write_bytes(b'test control')
    monkeypatch.setattr(runner, 'CONTROL_SHA256', hashlib.sha256(control.read_bytes()).hexdigest())
    monkeypatch.setattr(runner, 'require_gpu_free_processes', lambda p: {'gpu_context_absent':True})

    def execute(command, **kwargs):
        output = Path(command[command.index('--output')+1])
        if '--topology' not in command:
            output.write_text(json.dumps({'probe_pid':12,'source':'frozen','runtime':{},
                                         'identities':{'360':{},'361':{}}}))
            return subprocess.CompletedProcess(command, 0)
        topology = int(command[command.index('--topology')+1])
        arm = command[command.index('--arm')+1]
        calls.append((topology,arm))
        if len(calls)==1 and failure=='missing':
            return subprocess.CompletedProcess(command,1)
        output.write_text(json.dumps({'source':'wrong' if len(calls)==1 and failure=='identity' else 'frozen',
                                     'runtime':{},'identity':{},'topology':topology,'arm':arm}))
        return subprocess.CompletedProcess(command,1 if len(calls)==1 and failure=='row' else 0)

    monkeypatch.setattr(runner.subprocess, 'run', execute)
    monkeypatch.setattr(runner, 'validate', lambda row,*args: {'topology':row['topology'],'arm':row['arm']})
    output=tmp_path/'summary.json'
    with pytest.raises((RuntimeError,ValueError,FileNotFoundError)):
        runner.run(output,'frozen',tmp_path/'control.py')
    summary=json.loads(output.read_text())
    assert summary['status']=='failed' and summary['promotion_authorized'] is False
    assert len(calls)==(6 if failure=='row' else 1)
    if failure=='row':
        assert len(summary['rows'])==5 and len(summary['failures'])==1
        assert (tmp_path/'raw/360-control.validation.json').exists()


def test_initial_state_drift_is_rejected_before_readout():
    row={'source':'frozen','identity':{'arm_initial_sha256':{'parallel4':'expected'}},
         'runtime':{},'topology':360,'arm':'parallel4','parent_gate':{'gpu_context_absent':True},
         'status':'success','budget_seconds':14400,'size':4,'initial_sha256':'wrong'}
    probe={'identities':{'360':row['identity']},'runtime':{}}
    with pytest.raises(ValueError,match='initial parameter'):
        runner.validate(row,probe,'frozen',360,'parallel4')

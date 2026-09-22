"""Exact old-source identities and scripts gate both successor lanes."""
import json
from pathlib import Path
import pytest
from lab.maturation_search import predecessors as gate
from lab.maturation_search.protocol import PREDECESSOR_JOBS, PREDECESSOR_LANES, PREDECESSOR_SOURCE
from lab.landscape_search.plan import prepare


def fixtures(tmp_path, monkeypatch):
    monkeypatch.setattr(gate, 'ROOT', tmp_path)
    local = tmp_path/'run_data/landscape-search'/('prepared-'+PREDECESSOR_SOURCE[:12])
    name = 'landscape-original'
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design')/name
    identities, records, rows = {}, {}, []
    for index, (lane, job) in enumerate(zip(PREDECESSOR_LANES, PREDECESSOR_JOBS)):
        target = local/lane/'control'
        spec = prepare(target, remote, name+'-'+lane, PREDECESSOR_SOURCE, '/runtime/python', int(lane[-1]))
        identity = {key: str(getattr(spec, key)) for key in ('cluster', 'user', 'account', 'partition',
            'qos', 'job_name', 'experiment', 'result_path', 'source_sha256', 'script_sha256')}
        identity['job_id'] = job
        (target.parent/'identity.json').write_text(json.dumps(identity))
        identities[index] = identity
        records[lane] = dict(identity=identity, script_sha256=spec.script_sha256)
        rows.append('|'.join([job, 'galvani', 'gfh527', 'gehler', spec.job_name, 'PENDING', '0:0', '0', ''])+'|')
    receipt = dict(source=PREDECESSOR_SOURCE, local_root=str(local), remote_root=str(remote), name=name,
                   jobs=dict(zip(PREDECESSOR_LANES, PREDECESSOR_JOBS)))
    (local.parent/'deployment.json').write_text(json.dumps(receipt))
    return local, identities, dict(records=records, accounting='\n'.join(rows))


def test_local_receipt_and_remote_exact_readback(tmp_path, monkeypatch):
    local, expected, value = fixtures(tmp_path, monkeypatch)
    assert gate.local_identities()[1] == expected
    assert gate.checked_readback(value, expected) == expected
    destination = tmp_path/'new'
    destination.mkdir()
    monkeypatch.setattr(gate, 'ssh', lambda _: json.dumps(value).encode())
    assert gate.verify(destination) == expected
    assert len(list(destination.glob('predecessor-readback-*.json'))) == 1
    script = local/'lane-1/control/job.sbatch'
    script.write_bytes(script.read_bytes()+b'\nchanged\n')
    with pytest.raises(ValueError, match='local script'):
        gate.local_identities()


@pytest.mark.parametrize('state,exit_code,gpus', [
    ('RUNNING', '0:0', '1'), ('COMPLETING', '0:0', '1'), ('COMPLETED', '0:0', '1')])
def test_active_or_successful_predecessors_allow_dependency(tmp_path, monkeypatch, state, exit_code, gpus):
    _, expected, value = fixtures(tmp_path, monkeypatch)
    value['accounting'] = value['accounting'].replace('|PENDING|0:0|0||', f'|{state}|{exit_code}|400|cpu=4,gres/gpu={gpus}|')
    assert gate.checked_readback(value, expected) == expected


@pytest.mark.parametrize('mutation', ['failure', 'owner', 'gpu', 'duplicate', 'script', 'source'])
def test_invalid_predecessor_readback_refuses_all_dispatch(tmp_path, monkeypatch, mutation):
    _, expected, value = fixtures(tmp_path, monkeypatch)
    value = json.loads(json.dumps(value))
    if mutation == 'failure':
        value['accounting'] = value['accounting'].replace('PENDING|0:0', 'FAILED|1:0')
    elif mutation == 'owner':
        value['accounting'] = value['accounting'].replace('|gfh527|', '|other|')
    elif mutation == 'gpu':
        value['accounting'] = value['accounting'].replace('|PENDING|0:0|0||', '|RUNNING|0:0|10|gres/gpu=2|')
    elif mutation == 'duplicate':
        value['accounting'] += '\n'+value['accounting'].splitlines()[0]
    elif mutation == 'script':
        value['records']['lane-1']['script_sha256'] = 'f'*64
    elif mutation == 'source':
        value['records']['lane-3']['identity']['source_sha256'] = 'f'*64
    with pytest.raises(ValueError):
        gate.checked_readback(value, expected)

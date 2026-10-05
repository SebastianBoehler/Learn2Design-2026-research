"""Wave two depends only on fresh own-lane jobs; terminal gates precede dispatch."""
import json
from pathlib import Path
from types import SimpleNamespace
import pytest

from lab import sunday_dispatch as driver


def test_dispatch_retains_four_lanes_without_aged_out_smoke_dependency(tmp_path, monkeypatch):
    row = dict(local_root=str(tmp_path / 'local'), remote_root='/campaign', source='a'*64,
               name='sunday-test', jobs={'infra-smoke': '1000'})
    Path(row['local_root']).mkdir()
    plans, sent, attached = {}, [], []
    monkeypatch.setattr(driver, 'RUN', tmp_path)
    monkeypatch.setattr(driver, 'reserve', lambda row: None)
    monkeypatch.setattr(driver, 'bind_stage', lambda *args: None)

    def prepare(target, remote, task, source, python, index):
        target.mkdir(parents=True)
        spec = SimpleNamespace(index=index)
        plans[index] = dict(spec=spec, parents=())
        return spec

    def attach(target, spec, parents):
        plans[spec.index]['parents'] = tuple(x['job_id'] for x in parents)
        attached.append(spec.index)
        return spec

    def validate(target, spec, source, parents, kind):
        assert plans[spec.index]['parents'] == tuple(x['job_id'] for x in parents)

    def submit(local, remote, spec):
        sent.append(spec.index)
        return dict(job_id=str(2000+spec.index))

    monkeypatch.setattr(driver, 'prepare', prepare)
    monkeypatch.setattr(driver, 'attach', attach)
    monkeypatch.setattr(driver, 'validate_plan', validate)
    monkeypatch.setattr(driver, 'submit', submit)
    actual = driver.dispatch(row, '/python')
    assert sent == [0, 4, 1, 5, 2, 6, 3, 7]
    assert attached == [4, 5, 6, 7]
    assert all(plans[i]['parents'] == () for i in range(4))
    assert [plans[i]['parents'] for i in range(4, 8)] == [('2000',), ('2001',), ('2002',), ('2003',)]
    assert json.loads((tmp_path / 'deployment.json').read_text()) == actual
    assert (Path(row['local_root']) / 'dispatched-full.json').exists()


def test_failure_before_receipt_gate_never_dispatches(tmp_path, monkeypatch):
    monkeypatch.setattr(driver, 'RUN', tmp_path)
    monkeypatch.setattr(driver, 'authorized', lambda: None)
    local = tmp_path / 'local'; local.mkdir()
    source = 'a'*64
    (tmp_path / 'preparation.json').write_text(json.dumps(dict(local_root=str(local), source=source)))
    (tmp_path / 'deployment.json').write_text(json.dumps(dict(local_root=str(local), source=source)))
    (local / 'tests.json').write_text('{"exit_code":0}')
    monkeypatch.setattr(driver, 'validate_preparation', lambda *args: None)
    monkeypatch.setattr(driver, 'qualify', lambda *args: None)
    seen = []

    def capture(key):
        seen.append(key)
        if key == 'infra-smoke':
            return dict(status='validated_infrastructure')
        raise ValueError('not terminal')

    monkeypatch.setattr(driver, 'capture', capture)
    monkeypatch.setattr(driver, 'dispatch', lambda *args: pytest.fail('dispatched before terminal gate'))
    with pytest.raises(ValueError, match='not terminal'):
        driver.main()
    assert seen == ['infra-smoke', 'mechanics-0']

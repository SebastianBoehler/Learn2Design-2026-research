"""Read-only confirmation capture binds exact jobs and preserves failure evidence."""
import hashlib
import json
from pathlib import Path
import pytest


def fixture(tmp_path, monkeypatch, state='RUNNING'):
    from lab.reset_age import panel_capture_remote as remote
    row = dict(name='exp108-confirmation-20260910-094500-aaaaaaaa',source='a'*64, lanes={})
    for lane, start in [('a',101),('b',103)]:
        row['lanes'][lane] = dict(smoke_job_id=str(start),science_job_id=str(start+1))
        for kind, job in [('smoke',start),('science',start+1)]:
            directory = tmp_path/lane/kind
            directory.mkdir(parents=True)
            identity = dict(cluster='galvani',user='gfh527',account='gehler',
                source_sha256=row['source'],job_id=str(job),
                task_id=row['name']+f'-{lane}-{kind}',job_name=row['name']+f'-{lane}-{kind}')
            (directory/'identity.json').write_text(json.dumps(identity))
            observer = tmp_path/'observer'/identity['task_id'];observer.mkdir(parents=True)
            (observer/'state.json').write_text(json.dumps(dict(status='success')))
            (directory/'terminal.json').write_text(json.dumps(dict(state='COMPLETED',exit_code='0:0')))
            (directory/'outcome.json').write_text(json.dumps(dict(status='success')))
    def accounting(command, **kwargs):
        job = command[command.index('-j')+1]
        return f'{job}|gfh527|gehler|{state}|0:0|42|gres/gpu=1|node|start|end|a100-galvani|normal\n'
    monkeypatch.setattr(remote.subprocess,'check_output',accounting)
    return remote,row


def test_partial_capture_preserves_all_block_raw_bytes_and_exact_accounting(tmp_path,monkeypatch):
    remote,row = fixture(tmp_path,monkeypatch)
    path = tmp_path/'blocks/0/a/raw/rank4_reset_age-result.json'
    path.parent.mkdir(parents=True);path.write_text('{"status":"partial"}')
    payload = remote.gather(tmp_path,row,terminal=False)
    assert len(payload['accounting']) == 4
    assert payload['files'][str(path.relative_to(tmp_path))]['sha256'] == hashlib.sha256(path.read_bytes()).hexdigest()
    assert set(payload['accounting']) == {'a/smoke','a/science','b/smoke','b/science'}


@pytest.mark.parametrize('damage',['wrong_job','running','failed_observer','symlink'])
def test_terminal_capture_rejects_incomplete_or_wrong_evidence(tmp_path,monkeypatch,damage):
    remote,row = fixture(tmp_path,monkeypatch,state='RUNNING' if damage=='running' else 'COMPLETED')
    if damage == 'wrong_job': row['lanes']['a']['science_job_id'] = '999'
    if damage == 'failed_observer':
        (tmp_path/'observer'/(row['name']+'-a-science')/'state.json').write_text('{"status":"failed"}')
    if damage == 'symlink':
        (tmp_path/'a/science/control').mkdir()
        (tmp_path/'a/science/control/spec.json').symlink_to(tmp_path/'a/science/identity.json')
    with pytest.raises(ValueError): remote.gather(tmp_path,row,terminal=True)


def test_successful_terminal_capture_keeps_lifecycle_and_failure_bytes(tmp_path,monkeypatch):
    remote,row = fixture(tmp_path,monkeypatch,state='COMPLETED')
    # A successful infrastructure lifecycle still does not imply scientific eligibility.
    (tmp_path/'failures').mkdir()
    (tmp_path/'failures/a.json').write_text('{"error":"retained"}')
    payload = remote.gather(tmp_path,row,terminal=True)
    assert payload['terminal'] is True
    assert 'failures/a.json' in payload['files']
    assert all(f'{lane}/{kind}/terminal.json' in payload['files']
               for lane in ('a','b') for kind in ('smoke','science'))


def test_capture_requires_registered_pointer_before_any_connection(tmp_path,monkeypatch):
    from lab.reset_age import panel_capture
    def forbidden(*args): raise AssertionError('connection before exact registration')
    monkeypatch.setattr(panel_capture,'ssh',forbidden)
    with pytest.raises(FileNotFoundError): panel_capture.capture(tmp_path/'absent.json')


def test_registered_capture_retains_verified_bytes_and_rejects_path_escape(tmp_path,monkeypatch):
    from lab.reset_age import panel_capture
    remote,row = fixture(tmp_path/'remote',monkeypatch)
    name = 'exp108-confirmation-20260910-094500-aaaaaaaa'
    local = tmp_path/'run_data/exp108'/name; local.mkdir(parents=True)
    row.update(name=name,stage='confirmation',local_root=str(local),
        remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name)
    monkeypatch.setattr(panel_capture,'ROOT',tmp_path)
    pointer = local.parent/'latest.json';pointer.write_text(json.dumps(row))
    payload = remote.gather(tmp_path/'remote',row)
    monkeypatch.setattr(panel_capture,'ssh',lambda command: json.dumps(payload).encode())
    index_path = panel_capture.capture(pointer)
    index = json.loads(index_path.read_text());retained = Path(index['capture'])
    assert hashlib.sha256((retained/'hashes.json').read_bytes()).hexdigest() == index['hashes_sha256']
    hashes = json.loads((retained/'hashes.json').read_text())
    assert 'accounting.json' in hashes
    for name,digest in hashes.items():
        assert hashlib.sha256((retained/name).read_bytes()).hexdigest() == digest
    payload['files']['../escape.json'] = next(iter(payload['files'].values()))
    with pytest.raises(ValueError,match='relative'): panel_capture.capture(pointer)
    assert not (local/'escape.json').exists()


@pytest.mark.parametrize('damage',['task_escape','directory_symlink'])
def test_capture_rejects_escape_before_reading_other_evidence(tmp_path,monkeypatch,damage):
    remote,row = fixture(tmp_path,monkeypatch,state='COMPLETED')
    original_read = Path.read_text
    def read(path,*args,**kwargs):
        assert path.resolve().is_relative_to(tmp_path), 'read escaped the registered root'
        return original_read(path,*args,**kwargs)
    monkeypatch.setattr(Path,'read_text',read)
    path = tmp_path/'a/science/identity.json'
    if damage == 'task_escape':
        identity = json.loads(path.read_text());identity['task_id'] = '../../other-task'
        path.write_text(json.dumps(identity))
    else:
        outside = tmp_path.parent/(tmp_path.name+'-outside')
        (tmp_path/'a/science').rename(outside)
        (tmp_path/'a/science').symlink_to(outside,target_is_directory=True)
    with pytest.raises(ValueError): remote.gather(tmp_path,row,terminal=True)


def test_failed_transfer_retains_hashes_of_already_captured_evidence(tmp_path,monkeypatch):
    import base64
    from lab.reset_age import panel_capture
    name='exp108-confirmation-20260910-094500-aaaaaaaa'
    local=tmp_path/'run_data/exp108'/name;local.mkdir(parents=True)
    row=dict(name=name,stage='confirmation',source='a'*64,local_root=str(local),
        remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/'+name,
        lanes={'a':dict(smoke_job_id='101',science_job_id='102'),
               'b':dict(smoke_job_id='103',science_job_id='104')})
    pointer=local.parent/'latest.json';pointer.write_text(json.dumps(row))
    monkeypatch.setattr(panel_capture,'ROOT',tmp_path)
    encoded=base64.b64encode(b'valid').decode();digest=hashlib.sha256(b'valid').hexdigest()
    payload=dict(files={'first.json':dict(data=encoded,sha256=digest),
                        'second.json':dict(data=encoded,sha256='0'*64)},accounting={})
    monkeypatch.setattr(panel_capture,'ssh',lambda command:json.dumps(payload))
    with pytest.raises(ValueError,match='hash'):panel_capture.capture(pointer)
    error=json.loads(next(local.glob('capture-*/capture-error.json')).read_text())
    assert error['verified_sha256']['first.json']==digest
    assert not list(local.parent.glob('capture-*.json'))

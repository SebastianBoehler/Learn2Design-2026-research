"""Cleanup cannot touch a root until retained terminal evidence and live exclusion agree."""
import json
import pytest


def test_absent_confirmation_pointer_prevents_cleanup_connection(tmp_path,monkeypatch):
    from lab.reset_age import panel_cleanup
    monkeypatch.setattr(panel_cleanup,'ssh',lambda *args:pytest.fail('unexpected cloud connection'))
    with pytest.raises(FileNotFoundError):panel_cleanup.cleanup(tmp_path/'absent.json')


@pytest.mark.parametrize('damage',[None,'queued','changed_evidence'])
def test_remote_cleanup_checks_queue_and_fresh_hashes_before_removal(tmp_path,monkeypatch,damage):
    from pathlib import Path
    from lab.reset_age import panel_capture_remote, panel_cleanup
    from lab.tests.test_panel_capture import fixture
    name='exp108-confirmation-20260910-094500-aaaaaaaa'
    local_root=tmp_path/name
    remote,deployment=fixture(local_root,monkeypatch,state='COMPLETED')
    remote_base=Path('/mnt/lustre/work/gehler/gfh527/learn2design')
    deployment['remote_root']=str(remote_base/name)
    payload=remote.gather(local_root,deployment,terminal=True)
    accounting_command=remote.subprocess.check_output
    def command(argv,**kwargs):
        if argv[0]=='squeue':return '102\n' if damage=='queued' else ''
        return accounting_command(argv,**kwargs)
    monkeypatch.setattr(remote.subprocess,'check_output',command)
    if damage=='changed_evidence':(local_root/'a/science/extra.json').write_text('{}')
    def mapped_path(value):
        path=Path(value)
        return tmp_path/path.relative_to(remote_base) if path.is_relative_to(remote_base) else path
    namespace=dict(Path=mapped_path,subprocess=remote.subprocess,json=json,gather=remote.gather,
        DEPLOYMENT=deployment,EXPECTED_HASHES={name:item['sha256'] for name,item in payload['files'].items()},
        EXPECTED_ACCOUNTING=payload['accounting'],INVENTORY_HASH='f'*64)
    if damage:
        with pytest.raises(ValueError):exec(panel_cleanup.REMOTE,namespace)
        assert local_root.exists()
    else:
        exec(panel_cleanup.REMOTE,namespace)
        assert not local_root.exists()

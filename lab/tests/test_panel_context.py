"""A block cannot inherit another lane's identity or overwrite readiness evidence."""
import json
import pytest

SOURCE = 'a'*64


def prepare(tmp_path):
    from lab.reset_age.panel_context import create_context
    (tmp_path/'jobs.json').write_text(json.dumps(dict(source=SOURCE,jobs={'a':'101','b':'102'})))
    return create_context(tmp_path, SOURCE, 'a', 0)


def test_fresh_context_binds_cwd_source_method_and_exact_allocation(tmp_path):
    from lab.reset_age.panel_context import read_context
    path = prepare(tmp_path)
    row = read_context(path, SOURCE, 1000001, 'rank4_reset_age', '101')
    assert row['index'] == 0 and row['lane'] == 'a'
    for source,topology,method,job in [('b'*64,1000001,'rank4_reset_age','101'),
        (SOURCE,1000002,'rank4_reset_age','101'),(SOURCE,1000001,'rank4','101'),
        (SOURCE,1000001,'rank4_reset_age','102')]:
        with pytest.raises(ValueError): read_context(path,source,topology,method,job)


def test_context_is_no_clobber_and_rejects_copied_path_or_same_job(tmp_path):
    from lab.reset_age.panel_context import create_context, read_context
    path = prepare(tmp_path)
    with pytest.raises(FileExistsError): create_context(tmp_path,SOURCE,'a',0)
    copy = tmp_path/'copied.json'
    copy.write_bytes(path.read_bytes())
    with pytest.raises(ValueError): read_context(copy,SOURCE,1000001,'rank4_reset_age','101')
    (tmp_path/'jobs.json').write_text(json.dumps(dict(source=SOURCE,jobs={'a':'101','b':'101'})))
    with pytest.raises(ValueError): read_context(path,SOURCE,1000001,'rank4_reset_age','101')


def test_peer_failure_wins_over_ready_file_and_absence_is_bounded(tmp_path):
    from lab.reset_age.panel_context import wait_for
    path = tmp_path/'ready.json'
    with pytest.raises(TimeoutError): wait_for(path,tmp_path,0)
    path.write_text('{"ready":true}')
    assert wait_for(path,tmp_path,0) == {'ready':True}
    (tmp_path/'failures').mkdir()
    (tmp_path/'failures/b.json').write_text('{"error":"invalid arm"}')
    with pytest.raises(RuntimeError,match='failed'): wait_for(path,tmp_path,0)

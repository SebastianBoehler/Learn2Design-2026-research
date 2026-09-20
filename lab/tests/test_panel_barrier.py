"""Real files and concurrent callers exercise the two-lane scored-start barrier."""
from concurrent.futures import ThreadPoolExecutor
import json
import pytest
from lab.tests.panel_fixtures import probes


def prepare(root, index=0):
    from lab.reset_age.panel_context import create_context
    (root/'jobs.json').write_text(json.dumps(dict(source='a'*64,jobs={'a':'101','b':'102'})))
    contexts = [create_context(root,'a'*64,lane,index) for lane in ('a','b')]
    for path,probe in zip(contexts,probes()):
        (path.parent/'runtime_probe.json').write_text(json.dumps(probe))
    return contexts


@pytest.mark.parametrize('second,valid', [('09:50:00',True),('09:50:01',False)])
def test_both_lanes_validate_persisted_starts_and_compatibility(tmp_path,second,valid):
    from lab.reset_age.panel_barrier import coordinate
    paths = prepare(tmp_path)
    with ThreadPoolExecutor(max_workers=2) as pool:
        futures = [pool.submit(coordinate,path,'a'*64,1000001,method,job,
            {1000001:'b'*64},'2026-09-10T'+start+'+02:00')
            for path,method,job,start in zip(paths,['rank4_reset_age','rank4'],
                                             ['101','102'],['09:45:00',second])]
        for future in futures:
            if valid:
                row = future.result(timeout=5)
                assert row['start_skew_seconds'] == 300 and row['compatibility']['passed']
            else:
                with pytest.raises(ValueError,match='skew'): future.result(timeout=5)
    assert all((path.parent/'scored-start.json').exists() for path in paths)


def test_next_block_requires_both_prior_full_pair_validations(tmp_path):
    from lab.reset_age.panel_barrier import coordinate
    paths = prepare(tmp_path,1)
    with pytest.raises(FileNotFoundError):
        coordinate(paths[0],'a'*64,1000002,'rank4','101',
                   {1000001:'b'*64,1000002:'c'*64},'2026-09-10T13:55:00+02:00')
    assert not (paths[0].parent/'scored-start.json').exists()

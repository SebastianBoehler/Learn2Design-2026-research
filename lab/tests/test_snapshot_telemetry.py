import json
import pytest
from lab.telemetry.snapshots import SnapshotWriter


def test_sampling_and_events_are_distinct_and_never_invent_loss(tmp_path):
    writer = SnapshotWriter(tmp_path/'samples.jsonl', source='a'*64, base_hash='b'*64)
    row = dict(evaluation_id=1, branch_ids=['branch-1'], vectors=[[1., 2.]], losses=[.4], feasible=[True])
    assert writer.sample(seconds=1, **row)
    assert not writer.sample(seconds=59, **row)
    writer.event(seconds=60, kind='reset', branch_id='branch-1', parent_id=None, archive_evaluation_id=1)
    assert writer.sample(seconds=61, **row)
    writer.close()
    rows = [json.loads(s) for s in (tmp_path/'samples.jsonl').read_text().splitlines()]
    assert [r['kind'] for r in rows] == ['identity', 'evaluated', 'reset', 'evaluated']
    assert 'losses' not in rows[2] and writer.overhead_seconds > 0
    with pytest.raises(FileExistsError):
        SnapshotWriter(tmp_path/'samples.jsonl', source='a'*64, base_hash='b'*64)


def test_bad_snapshot_is_not_persisted(tmp_path):
    writer = SnapshotWriter(tmp_path/'samples.jsonl', source='a'*64, base_hash='b'*64)
    with pytest.raises(ValueError):
        writer.sample(seconds=1, evaluation_id=1, branch_ids=['x'], vectors=[[float('nan')]], losses=[0], feasible=[True])
    writer.close()
    assert len((tmp_path/'samples.jsonl').read_text().splitlines()) == 1

"""The submitted bytes preserve the approved resource and clock boundaries."""
from datetime import datetime
from pathlib import Path
import hashlib
import pytest
from lab.reset_age.deadline import require_score_admission, process_timeout


def test_deadlines_reject_late_scoring_and_bound_inflight_processes():
    require_score_admission('diagnostic', 0, datetime.fromisoformat('2026-09-09T20:20:00+02:00'))
    for index, stamp in enumerate(('2026-09-09T20:20:01+02:00','2026-09-09T22:00:01+02:00')):
        with pytest.raises(RuntimeError):
            require_score_admission('diagnostic', index, datetime.fromisoformat(stamp))
    require_score_admission('development', 0, datetime.fromisoformat('2026-09-09T23:50:00+02:00'))
    with pytest.raises(RuntimeError):
        require_score_admission('development', 0, datetime.fromisoformat('2026-09-09T23:50:01+02:00'))
    assert process_timeout(16200, datetime.fromisoformat('2026-09-11T06:59:00+02:00')) == 60
    with pytest.raises(RuntimeError):
        require_score_admission('confirmation', 0, datetime.fromisoformat('2026-09-11T03:00:01+02:00'))


@pytest.mark.parametrize('stage,topology,cap,experiment', [
    ('diagnostic',383,'03:30:00','EXP-106-reset-age-diagnostic'),
    ('development',385,'08:45:00','EXP-107-reset-age-development'),
])
def test_exact_science_request_is_source_bound(tmp_path,stage,topology,cap,experiment):
    from lab.reset_age.mlcloud_plan import prepare_plan
    number = '106' if stage=='diagnostic' else '107'
    root = Path('/mnt/lustre/work/gehler/gfh527/learn2design')/f'exp{number}-test'
    spec = prepare_plan(tmp_path, root, root.name+'-science', 'a'*64, topology, stage)
    batch = (tmp_path/'job.sbatch').read_bytes()
    assert spec.gpus==1 and spec.time_limit==cap and spec.experiment==experiment
    assert spec.script_sha256==hashlib.sha256(batch).hexdigest()
    assert f'--age-stage {stage}'.encode() in batch
    assert b'2026-09-11T07:00:00+02:00' in batch
    assert b'timeout --kill-after=10s' in batch


def test_bootstrap_carries_stage_to_isolated_runtime(tmp_path, monkeypatch):
    from lab.public_reference.runner import run
    from lab.public_reference.identity import fingerprint
    calls=[]
    monkeypatch.setattr('lab.public_reference.runner.subprocess.run', lambda c,**kw: calls.append(c))
    run(tmp_path/'summary.json', fingerprint(),383,venv=tmp_path/'venv',age_stage='diagnostic')
    assert calls[-1][-2:]==['--age-stage','diagnostic']

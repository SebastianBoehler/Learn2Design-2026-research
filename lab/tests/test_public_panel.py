"""Budget, seed, provenance and lifecycle boundaries of EXP116."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import pytest
from lab.public_panel import protocol, evidence
from lab.public_panel.plan import prepare_plan


def test_official_seed_pairs_and_repeat_schedule():
    import csv
    path = protocol.ROOT/'run_data/round1-release-20260911/seeds.csv'
    if path.exists():
        rows = list(csv.DictReader(path.open()))
        assert protocol.PAIRS == tuple((int(r['topology_seed']),int(r['optimizer_seed'])) for r in rows)
    cases = [protocol.assignment(lane,index)['official_run'] for lane in ('a','b') for index in range(6)]
    assert sorted(set(cases)) == list(range(1,11))
    assert cases.count(1) == cases.count(2) == 2
    assert all(cases.count(run) == 1 for run in range(3,11))
    with pytest.raises(ValueError):
        protocol.assignment('a',6)


def test_no_compressed_schedule_at_prefix_stop():
    from lab.public_panel.worker import PrefixObjective
    obj = PrefixObjective.__new__(PrefixObjective)
    obj._start_time = None
    obj._max_time = 14400
    obj._max_evals = None
    obj._evals_exceeded = False
    obj._time_offset = 3599
    assert not obj.budget_exceeded
    obj._time_offset = 3600
    assert obj.budget_exceeded
    assert obj.budget_progress_fraction == .25
    assert not obj.time_exceeded


def test_late_start_and_insufficient_remaining_time_rejected():
    protocol.admission(0,datetime.fromisoformat('2026-09-11T11:29:00+02:00'))
    with pytest.raises(RuntimeError):
        protocol.admission(0,datetime.fromisoformat('2026-09-11T11:31:00+02:00'))
    with pytest.raises(RuntimeError):
        protocol.admission(5,datetime.fromisoformat('2026-09-11T18:00:01+02:00'))


def test_signed_losses_feasibility_and_exact_cutoff():
    trace = [dict(seconds=100,losses=[.5,-9],feasible=[True,False]),
        dict(seconds=1799,losses=[-.2,None],feasible=[True,True]),
        dict(seconds=3600.01,losses=[-.9],feasible=[True])]
    assert evidence.checkpoints(trace) == {'900':.5,'1800':-.2,'3600':-.2}
    with pytest.raises(ValueError):
        evidence.checkpoints(list(reversed(trace)))


def test_plan_identity_and_no_unbounded_or_expired_batch(tmp_path):
    remote = Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp116r-public-panel-test')
    spec = prepare_plan(tmp_path,remote,'exp116-test-a','a'*64,'a')
    batch = (tmp_path/'job.sbatch').read_bytes()
    assert spec.gpus == 1 and spec.time_limit == '07:30:00'
    assert hashlib.sha256(batch).hexdigest() == spec.script_sha256
    assert b'2026-09-11T19:00:00+02:00' in batch
    assert b'timeout --kill-after=10s' in batch
    assert b'lab.public_panel.runner' in batch
    assert spec.account == 'gehler' and spec.user == 'gfh527'
    with pytest.raises(FileExistsError):
        prepare_plan(tmp_path,remote,'exp116-test-a','a'*64,'a')


def test_coordinator_import_does_not_initialize_jax():
    subprocess.run([sys.executable,'-c',
        'import sys; import lab.public_panel.runner; assert "jax" not in sys.modules'],check=True)


def test_packaged_science_and_all_ten_bases_are_frozen():
    from lab.public_panel.identity import verify_package
    identity = verify_package()
    assert identity['research_source'] == '87cacf80e54db3112fb74105f4792c1f676d048c09eda75ec376c82d5946c3da'
    bases = json.loads((protocol.HERE/'bases.json').read_text())
    assert len(bases['cases']) == 10 and bases['objective_evaluations'] == 0
    assert bases['numpy'] == '2.4.6'
    for run,row in bases['cases'].items():
        assert row['corpus_overlap'] is False and row['canonical_coverage'] is True
        assert row['identity']['topology_seed'] == protocol.PAIRS[int(run)-1][0]


def test_prior_reservations_prevent_new_launch(monkeypatch,tmp_path):
    from lab.public_panel import deploy
    monkeypatch.setattr(deploy,'ROOT',tmp_path)
    (tmp_path/'lab').mkdir()
    (tmp_path/'lab/round2_usage.json').write_text(json.dumps({'active_allocations':[{'source':'old'}]}))
    with pytest.raises(ValueError,match='remain reserved'):
        deploy.require_closure()


def test_capture_rejects_unregistered_paths_and_duplicate_jobs():
    from lab.public_panel.capture import registered
    row = dict(name='exp116r-public-panel-test',
        remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/exp116r-public-panel-test',
        lanes={'a':{'smoke_job_id':'1','science_job_id':'2'},
               'b':{'smoke_job_id':'3','science_job_id':'4'}})
    assert registered(row) == ['1','2','3','4']
    row['lanes']['b']['science_job_id'] = '2'
    with pytest.raises(ValueError):
        registered(row)
    row['remote_root'] = '/mnt/lustre/work/gehler/gfh527'
    with pytest.raises(ValueError):
        registered(row)


def test_cross_backend_samples_are_not_topology_identity():
    from copy import deepcopy
    from lab.public_panel.context import require_base
    expected = json.loads((protocol.HERE/'bases.json').read_text())['cases']['1']['identity']
    gpu = deepcopy(expected)
    gpu['population_sha256'] = 'f'*64
    gpu['fork_fingerprints'] = ['e'*64]*16
    require_base(1,gpu)
    for field in ('base_hash','topology_seed','optimizer_seed','proposal_seed'):
        changed = deepcopy(gpu)
        changed[field] = 'a'*64 if field=='base_hash' else changed[field]+1
        with pytest.raises(ValueError,match='reconstruction differs'):
            require_base(1,changed)
    gpu['fork_fingerprints'] = []
    with pytest.raises(ValueError,match='fingerprints incomplete'):
        require_base(1,gpu)

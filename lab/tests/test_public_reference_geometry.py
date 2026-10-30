"""The logit-metric experiment changes one expression and preserves screen evidence."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest
from lab.public_reference import protocol, runner
from lab.public_reference.identity import ASSETS
from lab.public_reference.logit_diversity import ORIGINAL, REPLACEMENT, variant_source, load
from lab.public_reference.mlcloud_plan import prepare_plan
from lab.public_reference.screen_audit import install, verify, compare_pair


def test_variant_changes_exactly_one_native_expression():
    original = (ASSETS/'rank4_compatible.py').read_text()
    changed = variant_source(original)
    assert changed.replace(REPLACEMENT, ORIGINAL, 1) == original
    assert sum(a != b for a, b in zip(original.splitlines(), changed.splitlines(), strict=True)) == 1
    module, identity = load(ASSETS/'rank4_compatible.py')
    assert identity['fork_sha256'] == hashlib.sha256(changed.encode()).hexdigest()
    algo = module.ParallelAdamSubmission()
    assert algo.screen_pool == 1024 and algo.screen_diverse == 64 and algo.kick_diverse
    assert algo.select_rule == 'extrap' and algo.lr_final_frac != 1.0


@pytest.mark.parametrize('source', ['', ORIGINAL+'\n'+ORIGINAL])
def test_variant_rejects_missing_or_duplicate_expression(source):
    with pytest.raises(ValueError): variant_source(source)


@pytest.mark.parametrize('topology,order', [(377, ('rank4_logit_diversity','rank4')),
                                         (379, ('rank4','rank4_logit_diversity'))])
def test_geometry_pair_plan_and_isolated_runner(tmp_path, monkeypatch, topology, order):
    from lab.public_reference import screen_audit
    monkeypatch.setattr(screen_audit, 'verify', lambda *a: None)
    monkeypatch.setattr(screen_audit, 'compare_pair', lambda *a: {})
    spec = prepare_plan(tmp_path/'plan', Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-geometry'),
                        'exp092-geometry-science', 'a'*64, topology, geometry_repeat=True)
    assert spec.time_limit == '09:00:00' and spec.experiment == 'EXP-101-logit-diversity-pairs'
    calls=[]
    def execute(command, **kwargs):
        calls.append(command)
        row=dict(source='s', identity={}, runtime={}, probe_pid=123)
        if '--method' in command: row['method']=command[command.index('--method')+1]
        Path(command[command.index('--output')+1]).write_text(json.dumps(row))
        return SimpleNamespace(check_returncode=lambda: None)
    monkeypatch.setattr(runner, 'require_source', lambda _: None)
    monkeypatch.setattr(runner, 'require_gpu_free_processes', lambda _: {})
    monkeypatch.setattr(runner.subprocess, 'run', execute)
    monkeypatch.setattr(runner, 'validate', lambda row,*a: {'method':row['method']})
    runner.run(tmp_path/'summary.json', 's', topology, geometry_repeat=True)
    assert tuple(c[c.index('--method')+1] for c in calls[1:]) == order


@pytest.mark.parametrize('topology,seeds', [(383,(92107,92207)),(384,(92108,92208))])
def test_fresh_native_is_one_four_hour_arm(tmp_path, topology, seeds):
    spec=prepare_plan(tmp_path,Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-breadth'),
                      'exp092-breadth-science','a'*64,topology,method='rank4')
    assert spec.time_limit=='05:00:00' and spec.experiment=='EXP-102-native-continuation-breadth'
    assert protocol.seeds(topology)==seeds and protocol.run_methods(topology)==('rank4',)


def test_screen_hook_retains_every_candidate_loss_and_selected_start(tmp_path):
    C=np.array([[1.,2.],[3.,4.]])
    M=np.array([.5,1001.])
    obj=SimpleNamespace(loss_history=[],is_feasible_history=[])
    def screen(obj,*args,**kwargs):
        obj.loss_history.extend([[.5],[.25]])
        obj.is_feasible_history.extend([[True],[False]])
        return C,M,None
    algo=SimpleNamespace(_screen_once=screen,_chunked_vg_aux=lambda *a: 'gradient')
    row={};install(algo,tmp_path/'result.json',row)
    result=algo._screen_once(obj)
    assert result[0] is C and result[1] is M
    assert algo._chunked_vg_aux(obj,C[:1],8)=='gradient'
    data=np.load(tmp_path/row['screen_audit']['screens'][0]['file'])
    np.testing.assert_array_equal(data['candidates'],C)
    np.testing.assert_array_equal(data['merits'],M)
    np.testing.assert_array_equal(data['losses'],[.5,.25])
    np.testing.assert_array_equal(data['feasible'],[True,False])
    assert row['screen_audit']['selected_starts']['arrays']['candidates']['shape']==[1,2]
    row['method']='rank4'
    row['algorithm_source']={'original_sha256':'a'*64,'fork_sha256':'a'*64,'changed_expressions':0}
    assert verify(row,tmp_path/'result.json','a'*64)['passed']
    screen_path=tmp_path/row['screen_audit']['screens'][0]['file']
    screen_path.write_bytes(screen_path.read_bytes()+b'corrupt')
    with pytest.raises(ValueError,match='artifact hash'): verify(row,tmp_path/'result.json','a'*64)


def test_conflicting_modes_fail_before_execution():
    with pytest.raises(ValueError): protocol.run_methods(377, selection_repeat=True, geometry_repeat=True)
    with pytest.raises(ValueError): protocol.run_methods(377, method='rank4', geometry_repeat=True)
    with pytest.raises(ValueError): protocol.run_methods(383, geometry_repeat=True)


def test_paired_screen_requires_entire_candidates_but_reports_numeric_drift():
    import copy
    arrays={k: {'sha256':'a','shape':[8,2],'dtype':'<f8'} for k in ('candidates','losses','merits','feasible')}
    native={'screen_audit':{'screens':[{'arrays':arrays}],'selected_starts':{'arrays':{'candidates':arrays['candidates']}}}}
    variant=copy.deepcopy(native)
    variant['screen_audit']['screens'][0]['arrays']['losses']['sha256']='b'
    result=compare_pair({'rank4':native,'rank4_logit_diversity':variant})
    assert result['complete_candidate_pool_equal'] and not result['losses_equal']
    variant['screen_audit']['screens'][0]['arrays']['candidates']['shape']=[4,4]
    with pytest.raises(ValueError,match='candidate pools'): compare_pair({'rank4':native,'rank4_logit_diversity':variant})


def test_deployment_pointer_is_reserved_once_before_cloud_mutation(tmp_path):
    pytest.importorskip('run_data.exp101.queue_night', reason='needs untracked raw data')
    from run_data.exp101.queue_night import publish_latest
    path=tmp_path/'latest.json'
    row=dict(name='owner',source='s',local_root='/local',remote_root='/remote')
    publish_latest(path,row,initial=True)
    with pytest.raises(FileExistsError): publish_latest(path,row,initial=True)
    with pytest.raises(AssertionError): publish_latest(path,dict(row,name='other'))
    publish_latest(path,dict(row,science_job_id='1'))
    assert json.loads(path.read_text())['science_job_id']=='1'


@pytest.mark.parametrize('topology', [383,384])
def test_fresh_geometry_is_one_guarded_four_hour_arm(tmp_path, topology):
    spec=prepare_plan(tmp_path,Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-fresh-geometry'),
                      'exp092-fresh-geometry-science','a'*64,topology,method='rank4_logit_diversity')
    script=(tmp_path/'job.sbatch').read_text()
    assert spec.time_limit=='04:30:00' and spec.experiment=='EXP-104-fresh-logit-diversity'
    assert protocol.run_methods(topology,'rank4_logit_diversity')==('rank4_logit_diversity',)
    assert protocol.EXP104_LATEST_START in script
    assert script.index('latest start passed') < script.index('lab.public_reference.runner')


@pytest.mark.parametrize('instant,allowed', [('2026-09-08T20:59:59+02:00',True),
                                          ('2026-09-08T21:00:01+02:00',False)])
def test_exp104_guard_rejects_delayed_start_before_payload(monkeypatch, instant, allowed):
    from datetime import datetime
    import shlex,sys
    from lab.public_reference.mlcloud_plan import latest_start_guard
    class Clock:
        @staticmethod
        def now(): return datetime.fromisoformat(instant)
        fromisoformat=staticmethod(datetime.fromisoformat)
    monkeypatch.setitem(sys.modules,'datetime',SimpleNamespace(datetime=Clock))
    code=shlex.split(latest_start_guard())[-1]
    if allowed: exec(code,{})
    else:
        with pytest.raises(AssertionError,match='latest start passed'): exec(code,{})


def test_exp104_smoke_has_same_start_guard_and_bound_script_hash(tmp_path):
    from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
    pytest.importorskip('run_data.exp101.queue_night', reason='needs untracked raw data')
    from run_data.exp101.queue_night import guarded_smoke
    remote=Path('/mnt/lustre/work/gehler/gfh527/learn2design/exp092-fresh-geometry')
    spec=prepare_smoke_plan(tmp_path,task_id='exp092-fresh-geometry-smoke',
        submission_nonce='exp092-fresh-geometry-smoke',cluster='galvani',user='gfh527',
        account='gehler',partition='a100-galvani',qos='normal',remote_campaign=remote/'smoke',
        remote_root=remote/'repo',remote_python='/usr/bin/python3',source_sha256='a'*64)
    spec=guarded_smoke(tmp_path,spec)
    batch=(tmp_path/'job.sbatch').read_bytes()
    assert protocol.EXP104_LATEST_START.encode() in batch
    assert hashlib.sha256(batch).hexdigest()==spec.script_sha256

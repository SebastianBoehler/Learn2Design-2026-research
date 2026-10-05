"""Preserve accounting when exact terminal jobs have left the live queue."""
import json
import subprocess

import pytest

from lab.october2_campaign.observe import program


def setup_root(root):
    identity=dict(job_id='2934120',cluster='galvani',user='gfh527',task_id='fixed',
        account='gehler',partition='a100-galvani',qos='normal',submission_nonce='fixed',
        source_sha256='source',script_sha256='script',experiment='campaign')
    (root/'source-manifest.json').write_text(json.dumps({'source_sha256':'source'}))
    (root/'plan.json').write_text(json.dumps({'assignments':{},'target':{'cluster':'galvani'}}))
    (root/'deployment.json').write_text(json.dumps({'tasks':{'NP':identity}}))
    lane=root/'lanes/NP';lane.mkdir(parents=True)
    (lane/'identity.json').write_text(json.dumps(identity))
    return lane,identity


def test_aged_out_queue_retains_error_and_terminal_accounting(tmp_path,monkeypatch,capsys):
    setup_root(tmp_path)
    monkeypatch.setattr(subprocess,'check_output',lambda argv,**k:
        'gfh527\n' if argv[0]=='id' else 'ClusterName = galvani\n')
    commands=[]
    def run(argv,**kwargs):
        commands.append(argv)
        if argv[0]=='squeue':return subprocess.CompletedProcess(argv,1,'','Invalid job id specified')
        if argv[0]=='scontrol':return subprocess.CompletedProcess(argv,1,'','Invalid job id specified')
        return subprocess.CompletedProcess(argv,0,
            '2934120|galvani|gfh527|gehler|a100-galvani|normal|FAILED|1:0|5|start|end|gres/gpu=1|fixed\n','')
    monkeypatch.setattr(subprocess,'run',run)
    exec(compile(program(str(tmp_path),'source'),'<observer>','exec'),{})
    row=json.loads(capsys.readouterr().out)['jobs']['NP']
    assert row['squeue_error']['returncode']==1
    assert row['sacct'].startswith('2934120|galvani|gfh527|gehler|')
    assert row['scontrol_error']['returncode']==1
    assert len(commands)==3 and all('2934120' in command for command in commands)


def test_changed_exact_identity_denied_before_scheduler_queries(tmp_path,monkeypatch):
    lane,identity=setup_root(tmp_path);identity['user']='another-user'
    (lane/'identity.json').write_text(json.dumps(identity))
    monkeypatch.setattr(subprocess,'check_output',lambda argv,**k:
        'gfh527\n' if argv[0]=='id' else 'ClusterName = galvani\n')
    def denied(*args,**kwargs):pytest.fail('scheduler inspected after identity mismatch')
    monkeypatch.setattr(subprocess,'run',denied)
    with pytest.raises(AssertionError):exec(compile(program(str(tmp_path),'source'),'<observer>','exec'),{})


def test_changed_live_cluster_denied_before_job_queries(tmp_path,monkeypatch):
    setup_root(tmp_path)
    monkeypatch.setattr(subprocess,'check_output',lambda argv,**k:
        'gfh527\n' if argv[0]=='id' else 'ClusterName = ferranti\n')
    def denied(*args,**kwargs):pytest.fail('job queried on the wrong live cluster')
    monkeypatch.setattr(subprocess,'run',denied)
    with pytest.raises(AssertionError):exec(compile(program(str(tmp_path),'source'),'<observer>','exec'),{})


@pytest.mark.parametrize('accounting',[
    '',
    '2934120|galvani|another-user|gehler|a100-galvani|normal|FAILED|1:0|5|start|end|gres/gpu=1|fixed',
    '2934120|galvani|gfh527|gehler|a100-galvani|normal|FAILED|1:0|5|start|end|gres/gpu=1|other-nonce',
])
def test_unverified_accounting_denied_before_queue_query(tmp_path,monkeypatch,accounting):
    setup_root(tmp_path)
    monkeypatch.setattr(subprocess,'check_output',lambda argv,**k:
        'gfh527\n' if argv[0]=='id' else 'ClusterName = galvani\n')
    def run(argv,**kwargs):
        assert argv[0]=='sacct' and '--user=gfh527' in argv
        return subprocess.CompletedProcess(argv,0,accounting,'')
    monkeypatch.setattr(subprocess,'run',run)
    with pytest.raises(AssertionError):exec(compile(program(str(tmp_path),'source'),'<observer>','exec'),{})


def test_live_job_owner_change_is_rejected(tmp_path,monkeypatch):
    setup_root(tmp_path)
    monkeypatch.setattr(subprocess,'check_output',lambda argv,**k:
        'gfh527\n' if argv[0]=='id' else 'ClusterName = galvani\n')
    def run(argv,**kwargs):
        if argv[0]=='sacct':
            output='2934120|galvani|gfh527|gehler|a100-galvani|normal|RUNNING|0:0|5|start|end|gres/gpu=1|fixed'
        elif argv[0]=='scontrol':
            output='JobId=2934120 UserId=another-user(1) Account=gehler Partition=a100-galvani QOS=normal Comment=fixed'
        else:output=''
        return subprocess.CompletedProcess(argv,0,output,'')
    monkeypatch.setattr(subprocess,'run',run)
    with pytest.raises(AssertionError):exec(compile(program(str(tmp_path),'source'),'<observer>','exec'),{})

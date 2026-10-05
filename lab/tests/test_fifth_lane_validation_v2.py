"""Empty native archives remain valid when a finite feasible child replaces them."""
import json
from pathlib import Path
import subprocess
import sys
import pytest
from lab.fifth_lane_validation import mechanism as original_gate
from lab.fifth_lane_validation_v2 import mechanism
from lab.final_round_campaign.validation import sha
from lab.final_round_sg.records import json_file
from test_fifth_lane_method import produce_rescue_evidence


@pytest.fixture
def evidence(tmp_path):
    produce_rescue_evidence(tmp_path,empty_archives=True)
    directory=tmp_path/'state'
    source=dict(fork_sha256='analytic-F5',correction_age_enabled=True)
    report=json.loads((directory/'summary.json').read_text())
    report['source']=source
    report['effective_thresholds']=[30.,60.,90.,120.]
    report['events'][0]['threshold']=30.
    for path in (directory/'event-00.json',directory/'next-update-00.json'):
        row=json.loads(path.read_text()); row['source']=source
        if path.name.startswith('event'): row['threshold']=30.
        json_file(path,row)
    report['events'][0]['evidence']['json']['sha256']=sha(directory/'event-00.json')
    json_file(directory/'summary.json',report)
    output=tmp_path/'output';output.mkdir();directory.rename(output/'method-state')
    return output,dict(qualification=True),dict(method_evidence=report,execution_fork=source)


def test_original_fault_reproduces_and_numeric_array_gate_passes(evidence):
    output,assignment,result=evidence
    with pytest.raises(TypeError):original_gate(output,assignment,result)
    proof=mechanism(output,assignment,result)
    assert proof['inserted_children']==2 and proof['verified_next_updates']==1


def test_correction_still_rejects_missing_continuation(evidence):
    output,assignment,result=evidence
    result['method_evidence']['next_updates']=[]
    json_file(output/'method-state/summary.json',result['method_evidence'])
    with pytest.raises(ValueError,match='continuation is missing'):
        mechanism(output,assignment,result)


def test_repaired_gate_runs_without_package_only_dependencies(evidence,tmp_path):
    output,assignment,result=evidence
    repo=tmp_path/'isolated'
    for name in ('lab/__init__.py','lab/fifth_lane_validation_v2.py',
                 'lab/final_round_campaign/__init__.py','lab/final_round_campaign/validation.py'):
        dst=repo/name;dst.parent.mkdir(parents=True,exist_ok=True)
        dst.write_bytes(Path(name).read_bytes())
    payload=tmp_path/'payload.json'
    payload.write_text(json.dumps(dict(assignment=assignment,result=result)))
    code='''import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from lab.fifth_lane_validation_v2 import mechanism
p=json.loads(Path(sys.argv[3]).read_text())
proof=mechanism(sys.argv[2],p['assignment'],p['result'])
assert proof['inserted_children']==2
'''
    run=subprocess.run([sys.executable,'-I','-B','-c',code,str(repo),str(output),str(payload)],
        capture_output=True,text=True,timeout=60)
    assert run.returncode==0,run.stderr

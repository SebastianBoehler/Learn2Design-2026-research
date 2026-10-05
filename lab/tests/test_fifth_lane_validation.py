"""Replay real produced insertion state and reject missing continuation proof."""
import json
from pathlib import Path
import pytest

from lab.fifth_lane_validation import mechanism
from lab.final_round_campaign.validation import sha
from lab.final_round_sg.records import json_file
from test_fifth_lane_method import test_real_rescue_preserves_incumbent_and_verifies_local_age_update as produce_evidence


@pytest.fixture
def evidence(tmp_path):
    # The producer test accelerates the event clock; retain its actual arrays.
    produce_evidence(tmp_path)
    directory=tmp_path/'state'
    source=dict(fork_sha256='analytic-F5',correction_age_enabled=True)
    report=json.loads((directory/'summary.json').read_text())
    report['source']=source
    report['effective_thresholds']=[30.,60.,90.,120.]
    report['events'][0]['threshold']=30.
    for path in (directory/'event-00.json',directory/'next-update-00.json'):
        row=json.loads(path.read_text()); row['source']=source
        if path.name.startswith('event'):
            row['threshold']=30.
        json_file(path,row)
    report['events'][0]['evidence']['json']['sha256']=sha(directory/'event-00.json')
    json_file(directory/'summary.json',report)
    output=tmp_path/'output'; output.mkdir()
    directory.rename(output/'method-state')
    return output,dict(qualification=True),dict(method_evidence=report,execution_fork=source)


def test_own_validator_reproduces_real_feasible_insertions(evidence):
    output,assignment,result=evidence
    proof=mechanism(output,assignment,result)
    assert proof['inserted_children']==2 and proof['verified_next_updates']==1


def test_own_validator_rejects_missing_child_update(evidence):
    output,assignment,result=evidence
    result['method_evidence']['next_updates']=[]
    json_file(output/'method-state/summary.json',result['method_evidence'])
    with pytest.raises(ValueError,match='continuation is missing'):
        mechanism(output,assignment,result)


def test_own_validator_rejects_modified_retained_arrays(evidence):
    output,assignment,result=evidence
    path=output/'method-state/event-00.npz'
    path.write_bytes(path.read_bytes()+b'changed')
    with pytest.raises(ValueError,match='hash differs'):
        mechanism(output,assignment,result)

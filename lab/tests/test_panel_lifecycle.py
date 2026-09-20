"""Terminal validation binds exact scheduler identities, batches and allocation seconds."""
import json
import pytest
from lab.tests.panel_terminal_fixtures import closure


def test_complete_lifecycle_returns_four_exact_debits_without_mutation(tmp_path):
    from lab.reset_age.panel_lifecycle import validate_lifecycle
    deployment=closure(tmp_path)
    result=validate_lifecycle(tmp_path,deployment)
    assert result['allocation_gpu_seconds']==151204
    assert set(row['job_id'] for row in result['jobs'])=={'101','102','103','104'}
    assert all(row['state']=='COMPLETED' for row in result['jobs'])


@pytest.mark.parametrize('damage',['batch','identity','outcome','observer','accounting','resources','clock'])
def test_terminal_lifecycle_rejects_inconsistent_proof(tmp_path,damage):
    from lab.reset_age.panel_lifecycle import validate_lifecycle
    deployment=closure(tmp_path)
    if damage=='batch': (tmp_path/'a/science/control/job.sbatch').write_text('changed')
    elif damage=='observer':
        path=tmp_path/'observer'/(deployment['name']+'-a-science')/'state.json'
        row=json.loads(path.read_text());row['exit_code']=1;path.write_text(json.dumps(row))
    elif damage in ('accounting','resources','clock'):
        path=tmp_path/'accounting.json';row=json.loads(path.read_text())
        old,new={'accounting':('COMPLETED','RUNNING'),'resources':('gres/gpu=1','gres/gpu=2'),
                 'clock':('|75600|','|1|')}[damage]
        row['a/science']=row['a/science'].replace(old,new);path.write_text(json.dumps(row))
    else:
        path=tmp_path/'a/science'/f'{damage}.json';row=json.loads(path.read_text())
        row['job_id']='999';path.write_text(json.dumps(row))
    with pytest.raises(ValueError):validate_lifecycle(tmp_path,deployment)


def test_terminal_confirmation_binds_full_science_and_actual_allocations(tmp_path):
    from lab.reset_age.panel_terminal import validate_terminal
    from lab.tests.panel_terminal_fixtures import full_closure
    deployment,bases=full_closure(tmp_path)
    # Fixtures ran in this temporary directory; retained_from must bind that origin.
    result=validate_terminal(tmp_path,deployment,bases,retained_from=tmp_path)
    assert result['terminal_closure_validated'] is True
    assert result['complete_pairs']==5 and result['confirmation_gate_passed'] is True
    assert result['lifecycle']['allocation_gpu_seconds']==151204


@pytest.mark.parametrize('damage',['summary','outside_allocation','duration'])
def test_terminal_report_rejects_disagreement_with_raw_science(tmp_path,damage):
    from lab.reset_age.panel_terminal import validate_terminal
    from lab.tests.panel_terminal_fixtures import full_closure
    deployment,bases=full_closure(tmp_path)
    if damage=='summary':
        path=tmp_path/'a/science/summary.json';row=json.loads(path.read_text());row['rows']=[]
        path.write_text(json.dumps(row))
    else:
        path=tmp_path/'accounting.json';row=json.loads(path.read_text())
        old='2026-09-10T09:30:00' if damage=='duration' else '2026-09-11T06:30:00'
        new='2026-09-10T10:30:00' if damage=='duration' else '2026-09-11T06:00:00'
        row['a/science']=row['a/science'].replace(old,new)
        if damage=='outside_allocation':
            row['a/science']=row['a/science'].replace('2026-09-10T09:30:00','2026-09-10T09:00:00')
        path.write_text(json.dumps(row))
    with pytest.raises(ValueError):validate_terminal(tmp_path,deployment,bases,retained_from=tmp_path)


def test_terminal_helper_checks_job_registry_before_lifecycle(tmp_path):
    from lab.reset_age.panel_terminal import validate_terminal
    deployment=closure(tmp_path)
    (tmp_path/'jobs.json').write_text(json.dumps(dict(source='a'*64,jobs={'a':'202','b':'204'})))
    with pytest.raises(ValueError,match='registry'):
        validate_terminal(tmp_path,deployment,{1000001:'b'*64},retained_from=tmp_path)

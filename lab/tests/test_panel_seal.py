"""No confirmation runtime is eligible without a full-development and panel seal."""
import copy
import json
from pathlib import Path
import pytest


def seal_fixture():
    from lab.reset_age.panel_seal import RESERVATION
    reservation = json.loads(RESERVATION.read_text())
    results = []
    for topology in (385,386):
        results.append(dict(topology=topology,passed=True,capture_hashes_sha256='f'*64,accounting_sha256='9'*64,rows=[dict(topology=topology,
            method=method,loss=loss,scored_seconds=14400,age_stage='development',
            correction_age={'passed':True},screen_audit={'passed':True})
            for method,loss in [('rank4',.43),('rank4_reset_age',.4)]],
            raw_hashes={'rank4':'a'*64,'rank4_reset_age':'b'*64},
            lifecycle={kind:dict(job_id=job,state='COMPLETED',observer_success=True)
                for kind,job in reservation['development_jobs'][str(topology)].items()}))
    return dict(schema='reset-age-confirmation-seal-v1',sealed_at='2026-09-10T08:00:00+02:00',
        reservation_sha256=reservation['reservation_sha256'],
        scientific_files=reservation['scientific_files'],
        development=dict(source=reservation['development_source'],results=results,
            validation_sha256='c'*64,capture_sha256='d'*64,validated_at='2026-09-10T07:30:00+02:00'),
        panel_audit=dict(sha256='e'*64,untouched=True,objective_evaluations=0,
                         completed_at='2026-09-10T07:45:00+02:00'))


def test_absent_seal_fails_before_confirmation_can_be_prepared(tmp_path,monkeypatch):
    from lab.reset_age import panel_seal
    monkeypatch.setattr(panel_seal,'SEAL',tmp_path/'absent.json')
    with pytest.raises(FileNotFoundError): panel_seal.require_seal()


@pytest.mark.parametrize('damage',[None,'missing_endpoint','negative_gate','changed_science',
                                  'unsealed_panel','late','missing_hash','running_job'])
def test_seal_requires_exact_complete_gate_and_unchanged_science(damage):
    from lab.reset_age.panel_seal import validate_seal
    row = copy.deepcopy(seal_fixture())
    if damage=='missing_endpoint': row['development']['results'][0]['rows'].pop()
    if damage=='negative_gate': row['development']['results'][0]['rows'][1]['loss'] = .44
    if damage=='changed_science': row['scientific_files']['state.py'] = 'f'*64
    if damage=='unsealed_panel': row['panel_audit']['untouched'] = False
    if damage=='late': row['sealed_at'] = '2026-09-10T09:00:01+02:00'
    if damage=='missing_hash': row['development']['results'][0]['raw_hashes']['rank4'] = ''
    if damage=='running_job': row['development']['results'][0]['lifecycle']['science']['state'] = 'RUNNING'
    if damage is None:
        assert set(validate_seal(row)) == set(range(1000001,1000006))
    else:
        with pytest.raises(ValueError): validate_seal(row)

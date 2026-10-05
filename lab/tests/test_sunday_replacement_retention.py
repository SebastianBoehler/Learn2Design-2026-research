"""Replacement scope, exact controller identity and durable local retention checks."""
import json
from pathlib import Path
import shutil
from types import SimpleNamespace

import pytest

from lab import sunday_replacement_retention as retention
from lab.sunday_power.plan import prepare
from lab.sunday_power.protocol import assignment


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value))


@pytest.fixture
def campaign(tmp_path):
    original = tmp_path/'sunday-power'
    run, prior = original/'replacement-plan', original/'prepared'
    manifest = {'source.py': 'a'*64}
    source = retention.digest_manifest(manifest)
    prior.mkdir(parents=True)
    (prior/'source.tar.gz').write_bytes(b'archive fixture; never executed')
    archive = retention.digest(prior/'source.tar.gz')
    write(prior/'manifest.json', manifest)
    write(original/'preparation.json', dict(source=source, local_root=str(prior), archive_sha256=archive))
    write(original/'deployment.json', dict(source=source, local_root=str(prior), jobs=retention.REPLACES))
    for key, job in retention.REPLACES.items():
        write(original/f'retention-{key}.json', dict(key=key, job_id=job, source=source,
            accounting=dict(job_id=job, state='FAILED' if key == 'arm-2' else 'CANCELLED',
                            cluster='galvani', user='gfh527', account='gehler')))
    decision = dict(source=source, choice='repeat', science_arms=8, full_endpoints_observed=0,
                    assignments=[assignment(i, 'repeat') for i in range(8)])
    write(prior/'decision.json', decision)
    write(run/'decision.json', decision)
    row = dict(source=source, local_root=str(run), remote_root=str(retention.PARENT/retention.NAME),
               name=retention.NAME, jobs={'arm-2':'300002', 'arm-6':'300006'})
    write(run/'deployment.json', row)
    write(run/'authorization.json', dict(approved=True, source=source, logical_indices=[2, 6],
                                       replaces=retention.REPLACES))
    write(run/'plan.json', dict(row, archive_sha256=archive, logical_indices=[2, 6],
                              replaces=retention.REPLACES))
    specs = {}
    for index in (2, 6):
        key = f'arm-{index}'
        spec = prepare(run/key/'control', retention.PARENT/retention.NAME,
            retention.NAME+'-'+key, source, '/runtime/python', index)
        write(run/key/'identity.json', spec.identity(row['jobs'][key]))
        specs[key] = spec
    return SimpleNamespace(original=original, run=run, prior=prior, row=row, specs=specs)


@pytest.mark.parametrize('key', ['arm-0', 'mechanics-2', 'infra-smoke', '../arm-2'])
def test_other_keys_fail_before_any_files_or_cloud(key, tmp_path):
    with pytest.raises(ValueError, match='unregistered replacement key'):
        retention.capture(key, tmp_path/'missing')


@pytest.mark.parametrize('field,value', [('approved', False), ('source', 'b'*64),
    ('logical_indices', [6, 2]), ('replaces', {'arm-2':'2919812', 'arm-6':'2919811'})])
def test_authorization_must_bind_exact_source_indices_and_failed_jobs(campaign, field, value):
    path = campaign.run/'authorization.json'
    approval = retention.read(path)
    approval[field] = value
    write(path, approval)
    with pytest.raises(ValueError, match='authorization, source or scope'):
        retention.identity('arm-2', campaign.original)


def test_identity_rejects_old_or_duplicate_job_and_changed_frozen_decision(campaign):
    path = campaign.run/'deployment.json'
    row = retention.read(path)
    row['jobs']['arm-6'] = row['jobs']['arm-2']
    write(path, row)
    with pytest.raises(ValueError, match='fresh and unique'):
        retention.identity('arm-2', campaign.original)
    write(path, campaign.row)
    with (campaign.run/'decision.json').open('a') as stream:
        stream.write('\n')
    with pytest.raises(ValueError, match='frozen decision'):
        retention.identity('arm-2', campaign.original)


def test_changed_script_cannot_bind_to_registered_job(campaign):
    (campaign.run/'arm-2/control/job.sbatch').write_text('different script')
    with pytest.raises(ValueError, match='ledger, source or script'):
        retention.identity('arm-2', campaign.original)


def terminal_transport(campaign, monkeypatch, *, complete=False, wrong_hash=False):
    key, spec = 'arm-2', campaign.specs['arm-2']
    job = campaign.row['jobs'][key]
    monkeypatch.setattr(retention, 'accounting', lambda actual: dict(job_id=actual,
        cluster='galvani', user='gfh527', account='gehler',
        state='COMPLETED' if complete else 'FAILED', exit_code='0:0' if complete else '1:0'))
    def ssh(command):
        assert str(retention.PARENT/retention.NAME/key/'outcome.json') in command
        return b'yes'
    monkeypatch.setattr(retention, 'ssh', ssh)
    monkeypatch.setattr(retention, 'remote_dir_exists', lambda path: False)
    def retain(origin, target):
        assert origin == retention.PARENT/retention.NAME/key
        shutil.copytree(campaign.run/key, target)
        outcome = dict(schema='learn2design.slurm-controller-outcome.v1',
            status='success' if complete else 'failed', task_id=spec.task_id,
            experiment=spec.experiment, submission_nonce=spec.submission_nonce,
            source_sha256=spec.source_sha256, script_sha256=spec.script_sha256,
            cluster=spec.cluster, user=spec.user)
        if complete:
            write(target/'result.json', dict(status='success'))
            outcome.update(job_id=job, state='COMPLETED', exit_code='0:0',
                result_sha256='0'*64 if wrong_hash else retention.digest(target/'result.json'))
        write(target/'outcome.json', outcome)
    monkeypatch.setattr(retention, 'retain_directory', retain)


def test_terminal_failure_is_retained_separately_and_cached_without_cloud(campaign, monkeypatch):
    originals = {p: p.read_bytes() for p in campaign.original.glob('retention-*.json')}
    terminal_transport(campaign, monkeypatch)
    receipt = retention.capture('arm-2', campaign.original)
    assert receipt['status'] == 'failed_allocation_retained'
    assert receipt['raw_directory'] is None and receipt['raw_files'] == {}
    assert receipt['job_id'] == '300002'
    assert Path(receipt['stage_directory']).parent == campaign.run/'retained/stages'
    assert all(p.read_bytes() == blob for p, blob in originals.items())
    monkeypatch.setattr(retention, 'accounting', lambda *a: pytest.fail('cached capture touched cloud'))
    assert retention.capture('arm-2', campaign.original) == receipt
    (Path(receipt['stage_directory'])/'logs').mkdir()
    (Path(receipt['stage_directory'])/'logs/changed').write_text('later modification')
    with pytest.raises(ValueError, match='retained replacement bytes'):
        retention.capture('arm-2', campaign.original)


def test_success_requires_controller_result_hash_and_scientific_raw(campaign, monkeypatch):
    terminal_transport(campaign, monkeypatch, complete=True, wrong_hash=True)
    with pytest.raises(ValueError, match='controller result hash'):
        retention.capture('arm-2', campaign.original)
    assert not (campaign.run/'retention-arm-2.json').exists()


def test_completed_job_without_raw_cannot_be_marked_valid(campaign, monkeypatch):
    terminal_transport(campaign, monkeypatch, complete=True)
    with pytest.raises(ValueError, match='no scientific raw'):
        retention.capture('arm-2', campaign.original)
    assert not (campaign.run/'retention-arm-2.json').exists()


def test_cached_receipt_cannot_point_to_original_or_missing_directory(campaign):
    receipt = dict(key='arm-2', source=campaign.row['source'], job_id='300002',
        accounting=dict(job_id='300002', cluster='galvani', user='gfh527', account='gehler'),
        stage_directory=str(campaign.original/'retained/stages/arm-2'), stage_files={},
        raw_directory=None, raw_files={})
    for target in (campaign.original/'retained/stages/arm-2', campaign.run/'retained/stages/arm-2'):
        receipt['stage_directory'] = str(target)
        with pytest.raises(ValueError, match='retained replacement bytes'):
            retention.reuse(receipt, campaign.run, 'arm-2', campaign.row['source'], '300002')


def test_scientific_validation_uses_verified_original_archive(campaign, monkeypatch):
    preparation = retention.read(campaign.original/'preparation.json')
    case = assignment(2, 'repeat')
    calls = []
    def frozen(archive, manifest, sha, code, args):
        calls.append((archive, manifest, sha, code, args))
        return SimpleNamespace(stdout='"validated_raw_failed_allocation"\n')
    monkeypatch.setattr(retention, 'frozen_python', frozen)
    assert retention.raw_status(campaign.run/'retained/raw/arm-2', campaign.row['source'],
        case, '300002', False, preparation) == 'validated_raw_failed_allocation'
    archive, manifest, sha, code, args = calls[0]
    assert archive == campaign.prior/'source.tar.gz'
    assert manifest == retention.read(campaign.prior/'manifest.json')
    assert sha == preparation['archive_sha256']
    assert 'lab.sunday_power.retention import raw_status' in code
    assert json.loads(args[2]) == case and args[3:] == ('300002', 'false')

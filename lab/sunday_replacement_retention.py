"""Retain only the two explicitly authorized replacement allocations."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import shlex

from lab.analysis.frozen_python import run as frozen_python
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_run import validate_outcome
from lab.followup_wave.deploy import spec_from, bind_stage
from lab.followup_wave.transport import ssh, verify_identity
from lab.fresh_panel_fu.retention import accounting, hashes, remote_dir_exists, retain_directory
from lab.probe_allocation.identity import digest_manifest
from lab.sunday_power.protocol import RUN as ORIGINAL_RUN, assignment, read_decision

NAME = 'sunday-power-replacement-20260927-0910-ffaf0930'
PARENT = Path('/mnt/lustre/work/gehler/gfh527/learn2design')
REPLACES = {'arm-2': '2919810', 'arm-6': '2919811'}


def read(path):
    return json.loads(Path(path).read_text())


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def identity(key, original_run=ORIGINAL_RUN):
    if key not in REPLACES:
        raise ValueError('unregistered replacement key')
    run = Path(original_run) / 'replacement-plan'
    original = read(Path(original_run) / 'deployment.json')
    preparation = read(Path(original_run) / 'preparation.json')
    approval, plan, row = (read(run/name) for name in
                           ('authorization.json', 'plan.json', 'deployment.json'))
    source = original['source']
    if (approval.get('approved') is not True or approval.get('source') != source or
            approval.get('logical_indices') != [2, 6] or approval.get('replaces') != REPLACES or
            {k: original['jobs'].get(k) for k in REPLACES} != REPLACES or
            preparation['source'] != source or original['local_root'] != preparation['local_root'] or
            plan['source'] != source or plan['archive_sha256'] != preparation['archive_sha256'] or
            plan['logical_indices'] != [2, 6] or plan['replaces'] != REPLACES or
            row['source'] != source or row['name'] != NAME or plan['name'] != NAME or
            Path(row['remote_root']) != PARENT/NAME or plan['remote_root'] != row['remote_root'] or
            Path(row['local_root']).resolve() != run.resolve() or
            Path(plan['local_root']).resolve() != run.resolve() or
            not set(row['jobs']) <= set(REPLACES) or key not in row['jobs']):
        raise ValueError('replacement authorization, source or scope differs')
    jobs = list(row['jobs'].values())
    if (len(jobs) != len(set(jobs)) or any(not isinstance(j, str) or not j.isascii() or
            not j.isdigit() or j in original['jobs'].values() for j in jobs)):
        raise ValueError('replacement job must be fresh and unique')
    for old_key, old_job in REPLACES.items():
        receipt = read(Path(original_run)/f'retention-{old_key}.json')
        terminal = receipt['accounting']
        if (receipt['key'] != old_key or receipt['job_id'] != old_job or receipt['source'] != source or
                terminal['job_id'] != old_job or terminal['state'] not in ('FAILED', 'CANCELLED') or
                (terminal['cluster'], terminal['user'], terminal['account']) !=
                ('galvani', 'gfh527', 'gehler')):
            raise ValueError('original failed-attempt evidence differs')
    prior = Path(preparation['local_root'])
    decision = read_decision(prior, source)
    if decision['choice'] != 'repeat' or (run/'decision.json').read_bytes() != (prior/'decision.json').read_bytes():
        raise ValueError('replacement changed the frozen decision')
    manifest = read(prior/'manifest.json')
    if digest_manifest(manifest) != source or digest(prior/'source.tar.gz') != preparation['archive_sha256']:
        raise ValueError('original scientific source archive differs')
    spec = spec_from(run/key/'control')
    bind_stage(spec, NAME+'-'+key, PARENT/NAME/key)
    ledger = read(run/key/'identity.json')
    verify_identity(ledger, spec)
    if (ledger['job_id'] != row['jobs'][key] or spec.source_sha256 != source or
            (spec.cluster, spec.user, spec.account) != ('galvani', 'gfh527', 'gehler') or
            digest(run/key/'control/job.sbatch') != spec.script_sha256):
        raise ValueError('replacement ledger, source or script differs')
    return run, row, spec, ledger, preparation, decision


def raw_status(directory, source, case, job, complete, preparation):
    prior = Path(preparation['local_root'])
    code = ('import json,sys;from pathlib import Path;'
            'from lab.sunday_power.retention import raw_status;'
            'print(json.dumps(raw_status(Path(sys.argv[1]),sys.argv[2],'
            'json.loads(sys.argv[3]),sys.argv[4],json.loads(sys.argv[5]))))')
    result = frozen_python(prior/'source.tar.gz', read(prior/'manifest.json'),
        preparation['archive_sha256'], code,
        (directory, source, json.dumps(case), job, json.dumps(complete)))
    return json.loads(result.stdout)


def reuse(receipt, run, key, source, job):
    terminal = receipt['accounting']
    if (receipt['key'] != key or receipt['source'] != source or receipt['job_id'] != job or
            terminal['job_id'] != job or
            (terminal['cluster'], terminal['user'], terminal['account']) != ('galvani', 'gfh527', 'gehler')):
        raise ValueError('existing replacement retention identity differs')
    for field, names, kind in (('stage_directory', 'stage_files', 'stages'),
                               ('raw_directory', 'raw_files', 'raw')):
        target = run/'retained'/kind/key
        saved = receipt[field]
        if saved is None:
            if field == 'stage_directory' or receipt[names]:
                raise ValueError('replacement retention directory missing')
        elif (Path(saved).resolve() != target.resolve() or not target.is_dir() or
              hashes(target) != receipt[names]):
            raise ValueError('retained replacement bytes or directory changed')
    return receipt


def capture(key, original_run=ORIGINAL_RUN):
    run, row, spec, ledger, preparation, decision = identity(key, original_run)
    job, source = ledger['job_id'], row['source']
    receipt_path = run/f'retention-{key}.json'
    if receipt_path.exists():
        return reuse(read(receipt_path), run, key, source, job)
    terminal = accounting(job)
    origin = Path(row['remote_root'])/key
    exists = ssh('test -f '+shlex.quote(str(origin/'outcome.json'))+' && printf yes || printf no').decode()
    if exists != 'yes':
        raise ValueError('terminal replacement controller outcome not yet durable')
    stage = run/'retained/stages'/key
    retain_directory(origin, stage)
    if (read(stage/'identity.json') != ledger or read(stage/'control/spec.json') != spec.as_dict() or
            digest(stage/'control/job.sbatch') != spec.script_sha256):
        raise ValueError('remote replacement ledger or script differs')
    outcome = read(stage/'outcome.json')
    expected = dict(task_id=spec.task_id, experiment=spec.experiment,
        submission_nonce=spec.submission_nonce, source_sha256=source,
        script_sha256=spec.script_sha256, cluster=spec.cluster, user=spec.user)
    if any(outcome.get(k) != v for k, v in expected.items()):
        raise ValueError('replacement controller outcome identity differs')
    complete = terminal['state'] == 'COMPLETED' and terminal['exit_code'] == '0:0'
    if complete:
        validate_outcome(outcome, spec)
        if outcome['job_id'] != job or outcome['result_sha256'] != digest(stage/'result.json'):
            raise ValueError('replacement controller result hash or job differs')
    raw, raw_files, status = None, {}, 'failed_allocation_retained'
    raw_origin = Path(row['remote_root'])/'raw'/key
    if remote_dir_exists(raw_origin):
        raw = run/'retained/raw'/key
        retain_directory(raw_origin, raw)
        case = assignment(int(key.split('-')[-1]), decision['choice'])
        status = raw_status(raw, source, case, job, complete, preparation)
        raw_files = hashes(raw)
    elif complete:
        raise ValueError('completed replacement has no scientific raw')
    receipt = dict(key=key, job_id=job, source=source, accounting=terminal, status=status,
        stage_directory=str(stage), stage_files=hashes(stage), raw_directory=str(raw) if raw else None,
        raw_files=raw_files, captured_at=datetime.now(timezone.utc).isoformat())
    reuse(receipt, run, key, source, job)
    frozen(receipt_path, receipt)
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('key', choices=sorted(REPLACES))
    print(json.dumps(capture(**vars(parser.parse_args())), indent=2))

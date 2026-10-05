"""Separate smoke, mechanics, then frozen two-wave dispatch; never resubmit."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.followup_wave.dependency import attach
from lab.followup_wave.deploy import (bind_stage, preflight, spec_from, submit, validate_preparation)
from .infrastructure import reserve, runtime_check, upload, send_decision
from .plan import prepare as science_plan, smoke_plan, validate_plan
from .protocol import RUN, authorized, read_decision


def deploy(stage):
    if stage not in ('smoke', 'mechanics', 'full'):
        raise ValueError('unregistered deployment stage')
    authorized()
    prep = json.loads((RUN / 'preparation.json').read_text())
    local, source = Path(prep['local_root']), prep['source']
    if json.loads((local / 'tests.json').read_text())['exit_code'] != 0:
        raise ValueError('prelaunch tests failed')
    validate_preparation(local, prep)
    if not (local / 'preflight.json').exists():
        preflight(local)
    python = runtime_check(local)
    pointer = RUN / 'deployment.json'
    if pointer.exists():
        row = json.loads(pointer.read_text())
        if row['source'] != source or row['local_root'] != str(local):
            raise ValueError('deployment source conflict')
    else:
        name = 'sunday-power-' + datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S') + '-' + source[:8]
        row = dict(name=name, source=source, local_root=str(local),
            remote_root='/mnt/lustre/work/gehler/gfh527/learn2design/' + name, jobs={})
        frozen(pointer, row)
    reserve(row)
    remote, name = Path(row['remote_root']), row['name']
    upload(local, remote, source)

    def dispatch(key, index, kind, predecessors=()):
        target = local / key / 'control'
        task_id = name + '-' + key
        if target.exists():
            spec = spec_from(target)
        elif kind == 'smoke':
            spec = smoke_plan(target, task_id=task_id, submission_nonce=task_id,
                cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
                qos='normal', remote_campaign=remote / key, remote_root=remote / 'repo',
                remote_python='/usr/bin/python3', source_sha256=source)
        else:
            spec = science_plan(target, remote, task_id, source, python, index, kind == 'mechanics')
            if predecessors:
                spec = attach(target, spec, predecessors)
        bind_stage(spec, task_id, remote / key)
        validate_plan(target, spec, source, predecessors, kind)
        identity = submit(target.parent, remote, spec)
        row['jobs'][key] = identity['job_id']
        save(pointer, row)
        save(local / 'dispatch-progress.json', row)
        reserve(row)
        return identity

    if stage == 'smoke':
        dispatch('infra-smoke', 0, 'smoke')
    else:
        from .retention import capture
        smoke = capture('infra-smoke')
        if smoke['status'] != 'validated_infrastructure':
            raise ValueError('infrastructure gate failed')
        predecessor = json.loads((local / 'infra-smoke/identity.json').read_text())
        if stage == 'mechanics':
            for index in range(4):
                dispatch(f'mechanics-{index}', index, 'mechanics', (predecessor,))
        else:
            from .decision import verify_readiness
            decision = read_decision(local, source)
            verify_readiness(decision)
            send_decision(local, remote)
            for lane in range(4):
                previous = predecessor
                for index in (lane, lane + 4):
                    previous = dispatch(f'arm-{index}', index, 'arm', (previous,))
    receipt = local / f'dispatched-{stage}.json'
    if not receipt.exists():
        frozen(receipt, row)
    return row


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=('smoke', 'mechanics', 'full'))
    print(json.dumps(deploy(**vars(parser.parse_args())), indent=2))

"""Qualified local-only continuation after terminal mechanics; science stays frozen.

Slurm discards completed jobs after MinJobAge. Wave one is admitted by durable
terminal receipts, and only wave two needs a fresh scheduler dependency.
"""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.durable_json import write_json_durable as save
from lab.followup_wave.dependency import attach
from lab.followup_wave.deploy import bind_stage, spec_from, submit, validate_preparation
from lab.sunday_power.decision import verify_readiness
from lab.sunday_power.infrastructure import reserve, runtime_check, send_decision
from lab.sunday_power.plan import prepare, validate_plan
from lab.sunday_power.protocol import ROOT, RUN, authorized, read_decision
from lab.sunday_power.retention import capture


def qualify(local, source):
    paths = [ROOT / 'lab/sunday_dispatch.py', ROOT / 'lab/tests/test_sunday_dispatch.py']
    manifest = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    receipt_path = local / 'full-driver.json'
    if receipt_path.exists():
        receipt = json.loads(receipt_path.read_text())
        if receipt['source'] != source or receipt['driver_manifest'] != manifest or receipt['exit_code'] != 0:
            raise ValueError('full driver qualification changed')
        return receipt
    result = subprocess.run([sys.executable, '-m', 'pytest', '-q', '-o', 'addopts=', str(paths[1])],
        cwd=ROOT, capture_output=True, text=True,
        env=dict(os.environ, PYTEST_DISABLE_PLUGIN_AUTOLOAD='1'))
    if result.returncode:
        raise ValueError('full-driver tests failed: ' + result.stdout + result.stderr)
    if any(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != sha for name, sha in manifest.items()):
        raise ValueError('driver changed during tests')
    for path in paths:
        (local / path.name).write_bytes(path.read_bytes())
    receipt = dict(source=source, driver_manifest=manifest, exit_code=result.returncode,
        stdout=result.stdout, stderr=result.stderr, at=datetime.now(timezone.utc).isoformat(),
        reason='Completed mechanics gated by durable receipts; no dependency on aged-out smoke job',
        scientific_archive_changed=False)
    frozen(receipt_path, receipt)
    return receipt


def dispatch(row, python):
    """Called only after all durable gates; identities remain exact and no-retry."""
    local, remote, source = Path(row['local_root']), Path(row['remote_root']), row['source']
    for lane in range(4):
        previous = None
        for index in (lane, lane + 4):
            key, task_id = f'arm-{index}', row['name'] + f'-arm-{index}'
            target = local / key / 'control'
            parents = (previous,) if previous is not None else ()
            if target.exists():
                spec = spec_from(target)
            else:
                spec = prepare(target, remote, task_id, source, python, index)
                if parents:
                    spec = attach(target, spec, parents)
            bind_stage(spec, task_id, remote / key)
            validate_plan(target, spec, source, parents, 'arm')
            previous = submit(target.parent, remote, spec)
            row['jobs'][key] = previous['job_id']
            save(RUN / 'deployment.json', row)
            save(local / 'dispatch-progress.json', row)
            reserve(row)
    if not (local / 'dispatched-full.json').exists():
        frozen(local / 'dispatched-full.json', row)
    return row


def main():
    authorized()
    prep = json.loads((RUN / 'preparation.json').read_text())
    row = json.loads((RUN / 'deployment.json').read_text())
    local, source = Path(prep['local_root']), prep['source']
    if row['local_root'] != str(local) or row['source'] != source:
        raise ValueError('Sunday deployment source conflict')
    validate_preparation(local, prep)
    if json.loads((local / 'tests.json').read_text())['exit_code'] != 0:
        raise ValueError('scientific prelaunch tests failed')
    qualification = qualify(local, source)
    if capture('infra-smoke')['status'] != 'validated_infrastructure':
        raise ValueError('infrastructure gate failed')
    # Even a failed optional B must be terminal and retained before using four lanes.
    for index in range(4):
        capture(f'mechanics-{index}')
    decision = read_decision(local, source)
    verify_readiness(decision)
    gate = dict(source=source, archive_sha256=prep['archive_sha256'],
        decision_sha256=hashlib.sha256((local / 'decision.json').read_bytes()).hexdigest(),
        mechanics_receipts=decision['mechanics_receipts'],
        driver_manifest=qualification['driver_manifest'])
    if (local / 'full-launch-gate.json').exists():
        if json.loads((local / 'full-launch-gate.json').read_text()) != gate:
            raise ValueError('full launch gate changed')
    else:
        frozen(local / 'full-launch-gate.json', gate)
    python = runtime_check(local)
    send_decision(local, Path(row['remote_root']))
    row['full_driver_receipt'] = str(local / 'full-driver.json')
    print(json.dumps(dispatch(row, python), indent=2))


if __name__ == '__main__':
    main()

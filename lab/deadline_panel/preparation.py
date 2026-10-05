"""Offline source bundle and bounded Slurm scripts; this module never submits."""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex
import zipfile

from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.campaigns.slurm_spec import SlurmJobSpec
from .allocation import digest
from .methods import ROOT, source_files
from .selection import select_challenger


WORK = Path('/mnt/lustre/work/gehler/gfh527/learn2design')
PYTHON = str(WORK / 'exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python')
CONTROL = ('durable_artifacts', 'durable_json', 'mlcloud_smoke_payload', 'mlcloud_smoke_plan',
           'runtime_provenance', 'runtime_provenance_v2', 'remote_tasks', 'remote_worker',
           'resilient_remote_tasks', 'mlcloud_remote_tasks', 'mlcloud_resilient_tasks')


def render(local, remote, name, source, python, key, case):
    if case['method'] == 'W':
        raise ValueError('W requires a durable selection from all six completed arms')
    campaign = remote / key
    local.mkdir(parents=True, exist_ok=False, mode=0o700)
    frozen(local / 'assignment.json', case)
    task = name + '-' + key
    spec = SlurmJobSpec(task_id=task, experiment='DEADLINE-PANEL-20260928',
        submission_nonce=task, cluster='galvani', user='gfh527', account='gehler',
        partition='a100-galvani', qos='normal', job_name=task,
        campaign_dir=campaign, stdout_path=campaign / 'logs/%j.out',
        stderr_path=campaign / 'logs/%j.err', result_path=campaign / 'process.json',
        source_sha256=source, script_sha256='0' * 64, nodes=1, tasks=1,
        gpus=1, cpus=4, memory='32G',
        time_limit='00:30:00' if case['allocation_seconds'] == 1800 else '04:30:00',
        controller_timeout_seconds=86400)
    batch = render_smoke_batch(spec, remote_python=python, remote_root=remote / 'repo').decode()
    command = [python, '-m', 'lab.deadline_panel.allocation', '--root', str(remote),
               '--key', key, '--assignment-sha256', digest(local / 'assignment.json')]
    batch = batch[:batch.rfind('exec ')] + (
        'export JAX_ENABLE_X64=1\nexport PYTHONHASHSEED=0\n'
        'export JAX_ENABLE_COMPILATION_CACHE=false\nexport PYTHONDONTWRITEBYTECODE=1\n'
        'export OMP_NUM_THREADS=4\nexport OPENBLAS_NUM_THREADS=4\n'
        f'export MPLCONFIGDIR={shlex.quote(str(campaign / "mpl-cache"))}\n'
        'exec ' + shlex.join(command) + '\n')
    batch = batch.replace('set -euo pipefail',
        '#SBATCH --no-requeue\nset -euo pipefail', 1).encode()
    spec = replace(spec, script_sha256=hashlib.sha256(batch).hexdigest())
    spec.validate()
    (local / 'job.sbatch').write_bytes(batch)
    frozen(local / 'spec.json', spec.as_dict())
    return spec


def prepare(output, plan_path, package, name):
    plan = json.loads(plan_path.read_text())
    seconds = sum(arm['allocation_seconds'] for arm in plan['arms']) + 5 * 1800 + 300
    if plan['arms'][14]['method'] != 'W' or plan['a100_max_allocation_gpu_seconds'] != seconds:
        raise ValueError('expected W arm and exact bounded full/mechanics/infrastructure budget')
    output.mkdir(parents=True, exist_ok=False, mode=0o700)
    remote = WORK / name
    files = {('package/' + str(p.relative_to(package.resolve()))) if p.is_relative_to(package.resolve())
             else ('repo/' + str(p.relative_to(ROOT))): p for p in source_files(package)}
    for name_module in CONTROL:
        path = ROOT / f'lab/campaigns/{name_module}.py'
        files['repo/' + str(path.relative_to(ROOT))] = path
    for path in (ROOT / 'lab/campaigns').glob('slurm_*.py'):
        files['repo/' + str(path.relative_to(ROOT))] = path
    for name_module in ('experiment', 'experiment_context', 'experiment_scoring'):
        path = ROOT / f'lab/{name_module}.py'
        files['repo/' + str(path.relative_to(ROOT))] = path
    files['plan.json'] = plan_path
    hashes = {}
    with zipfile.ZipFile(output / 'source.zip', 'x', compression=zipfile.ZIP_DEFLATED) as archive:
        for member, path in sorted(files.items()):
            data = path.read_bytes()
            hashes[member] = hashlib.sha256(data).hexdigest()
            archive.writestr(member, data)
        source = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
        manifest = dict(source_sha256=source, files=hashes)
        archive.writestr('source-manifest.json', json.dumps(manifest, indent=2) + '\n')
    frozen(output / 'source-manifest.json', manifest)
    frozen(output / 'plan.json', plan)
    task = name + '-infra-smoke'
    prepare_smoke_plan(output / 'infra-smoke', task_id=task, submission_nonce=task,
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani', qos='normal',
        remote_campaign=remote / 'infra-smoke', remote_root=remote / 'repo',
        remote_python='/usr/bin/python3', source_sha256=source)
    for arm in plan['arms']:
        if arm['method'] != 'W':
            render(output / f'arm-{arm["index"]}', remote, name, source, PYTHON,
                   f'arm-{arm["index"]}', dict(arm, stop_seconds=14400))
    mechanics_case = next(case for case in plan['contexts']
                          if case['case'] == plan['mechanics']['case'])
    for index, method in enumerate(('S', 'N', 'C', 'R', 'U')):
        case = dict(mechanics_case, method=method, stop_seconds=600, allocation_seconds=1800,
                    wave=0 if index < 3 else 1, lane=index % 3 + 1)
        render(output / f'mechanics-{index}', remote, name, source, PYTHON,
               f'mechanics-{index}', case)
    proposal = dict(state='offline_proposed_not_authorized', remote_root=str(remote),
        runtime_python=PYTHON, runtime_path_verified=False, source_sha256=source,
        archive_sha256=digest(output / 'source.zip'), static_science_scripts=14,
        mechanics_scripts=5, infrastructure_scripts=1, deferred_arm=14, max_concurrent_gpus=3,
        max_allocation_gpu_seconds=seconds, max_allocation_gpu_hours=seconds / 3600, name=name,
        remaining=['authorized live preflight and new infrastructure smoke',
                   'runtime/dependency compatibility and mechanics review',
                   'controlled release at most three exact registered allocations at a time',
                   'render arm-14 only after source/raw verified six-arm selection'])
    frozen(output / 'proposal.json', proposal)
    return proposal


def render_selected(output, records_root):
    """Offline barrier: validate retained science, freeze W, then render one script."""
    from lab.experiment_scoring import endpoint
    proposal = json.loads((output / 'proposal.json').read_text())
    plan = json.loads((output / 'plan.json').read_text())
    records = {}
    for index in range(6, 12):
        directory = records_root / f'arm-{index}'
        receipt = json.loads((directory / 'process.json').read_text())
        if receipt.get('status') != 'success' or receipt.get('source_sha256') != proposal['source_sha256']:
            raise ValueError('selection requires six successful frozen-source process receipts')
        for name, expected in receipt['files'].items():
            path = directory / name
            if not path.resolve().is_relative_to(directory.resolve()) or digest(path) != expected:
                raise ValueError('selection raw bytes differ')
        for name in ('result.json', 'horizon.json', 'trace.json', 'source.zip'):
            if 'run/' + name not in receipt['files']:
                raise ValueError('selection receipt misses required raw evidence')
        result = json.loads((directory / 'run/result.json').read_text())
        trace = json.loads((directory / 'run/trace.json').read_text())['trace']
        if endpoint(trace, budget_seconds=14400) != result['endpoint']:
            raise ValueError('selection endpoint differs from admitted raw trace')
        records[index] = dict(result=result,
            horizon=json.loads((directory / 'run/horizon.json').read_text()))
    decision = select_challenger(plan, records)
    frozen(output / 'selection.json', decision)
    case = dict(plan['arms'][14], method=decision['selected_method'], stop_seconds=14400)
    return render(output / 'arm-14', Path(proposal['remote_root']), proposal['name'],
                  proposal['source_sha256'], proposal['runtime_python'], 'arm-14', case).as_dict()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--plan', type=Path)
    parser.add_argument('--package', type=Path)
    parser.add_argument('--name')
    parser.add_argument('--selection-records', type=Path)
    args = parser.parse_args()
    if args.selection_records:
        result = render_selected(args.output, args.selection_records)
    elif args.plan and args.package and args.name:
        result = prepare(args.output, args.plan, args.package, args.name)
    else:
        parser.error('provide plan/package/name or selection-records')
    print(json.dumps(result, indent=2))

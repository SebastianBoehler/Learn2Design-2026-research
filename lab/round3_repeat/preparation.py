"""Prepare four source-bound repeat lanes locally; never connect or launch."""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import shlex
import tempfile
import zipfile

from lab.campaigns.mlcloud_smoke_plan import prepare_smoke_plan
from lab.campaigns.mlcloud_smoke_payload import render_smoke_batch
from lab.campaigns.slurm_spec import SlurmJobSpec
from lab.round3_campaign.deployment import FLAGS, PROBE, write_control
from lab.round3_campaign.driver import read, verify_source
from .driver import ARMS, CAMPAIGN

ROOT = Path(__file__).resolve().parents[2]
ORIGINAL = ROOT / 'run_data/round3-preparation-20260929/campaign-galvani-independent'
REMOTE = Path('/mnt/lustre/work/gehler/gfh527/learn2design/round3-repeat-20260930-armed')
PYTHON = '/mnt/lustre/work/gehler/gfh527/learn2design/exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python'
TARGET = dict(cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
              qos='normal', ssh_alias='mlcloud-galvani')


def encoded(value):
    return (json.dumps(value, indent=2, allow_nan=False) + '\n').encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def prepare(output):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError('repeat source already exists')
    original = verify_source(ORIGINAL)
    members = {name: (ORIGINAL / name).read_bytes() for name in original['files']}
    assignments = {}
    cases = [('F1repeat', 1447428338, 930101,
              '23fe1c916394c64d803d27bb99efa8a7ac37f8efaa19a077312af8719ff1a5df'),
             ('F3repeat', 538265998, 930103,
              '30b00e6682280419658dddc89b5fcf7bc98a53c6a06b10ec8083c66bc8c995f1')]
    for case, topology, optimizer, base in cases:
        for method in ('N', 'R'):
            arm = case + '-' + method
            assignments[arm] = dict(arm=arm, case=case, method=method, topology_seed=topology,
                optimizer_seed=optimizer, base_hash=base, budget_seconds=14400,
                stop_seconds=14400, participant_runtime_cap_seconds=16200,
                package_sha256=original['files'][f'packages/{method}.zip'])
            members[f'assignments/{arm}.json'] = encoded(assignments[arm])
    plan = dict(campaign=CAMPAIGN, target=TARGET, arms=list(ARMS), assignments=assignments,
        allocation_seconds=16800, max_allocated_gpu_seconds=67440, max_concurrent_gpus=4,
        infrastructure_seconds=240, retries=0, replacement_arms=0,
        latest_start='2026-09-30T14:00:00+02:00', validation_latest='2026-09-30T18:40:00+02:00',
        review_target='2026-09-30T18:45:00+02:00', deadline='2026-09-30T13:59:00+02:00',
        current_submission=366, remote_root=str(REMOTE), runtime_executable=PYTHON,
        selection='Reuse outcome-selected F1/F3; one new optimizer seed per case shared across N/R. Replication, not new topologies.',
        decision='Report repeated means within F1/F3 and three-case N/R means with F2 unchanged; keep first-seed and repeat-only analyses separate. No imputation or early pruning. An incomplete repeat panel cannot reverse the complete-panel decision automatically.',
        submission_authority='Current submission request authorizes final Round3 decision; no duplicate upload. No final-round upload.',
        infrastructure_reuse='Qualify shared runtime with exact predecessor2928369; verify worker/validator/runtime/PROBE/packages byte equality before science release. No second infrastructure allocation.',
        cloud_authority='User explicitly selected F1/F3 N/R repeats and said start these4lanes rn; then explicitly approved the same four repeats after13:59. Cap four GPUs and one four-hour science arm per lane; no retry or remote cleanup.')
    members['repeat-plan.json'] = encoded(plan)
    for path in Path(__file__).parent.glob('*.py'):
        members['repo/' + path.relative_to(ROOT).as_posix()] = path.read_bytes()
    hashes = {name: digest(data) for name, data in sorted(members.items())}
    source = digest(json.dumps(hashes, sort_keys=True).encode())
    members['source-manifest.json'] = encoded(dict(files=hashes, source_sha256=source))
    output.mkdir(mode=0o700, parents=True)
    for name, data in members.items():
        path = output / name
        path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        path.write_bytes(data)
    (output / 'repeat-authorization.json').write_bytes(encoded(dict(campaign=CAMPAIGN,
        source_sha256=source, authorized=True, arms=list(ARMS), max_concurrent_gpus=4,
        max_allocated_gpu_seconds=67440)))
    tasks = {}
    with tempfile.TemporaryDirectory() as temp:
        infra = prepare_smoke_plan(Path(temp), task_id='r3-repeat-0930-infra',
            submission_nonce='r3-repeat-0930-infra', remote_campaign=REMOTE / 'infra-smoke',
            remote_root=REMOTE / 'repo', remote_python='/usr/bin/python3',
            source_sha256=source, **{k: TARGET[k] for k in ('cluster','user','account','partition','qos')})
    infra = replace(infra, time_limit='00:04:00')
    batch = render_smoke_batch(infra, remote_python='/usr/bin/python3', remote_root=REMOTE/'repo').decode()
    probe = shlex.join(['srun', '--exclusive', '--exact', '--nodes=1', '--ntasks=1',
        '--gpus-per-task=1', '--gpu-bind=single:1', '--cpus-per-task=2', '--cpu-bind=threads',
        '--mem=8G', '--time=00:03:00', '--kill-on-bad-exit=1', '--wait=10', PYTHON,
        '-I', '-B', '-c', PROBE, str(REMOTE/'runtime-policy.json'),
        str(REMOTE/'infra-smoke/runtime-metadata.json')])
    batch = batch.replace('\nexec ', '\n'+FLAGS+probe+'\nexec ', 1)
    batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
    batch = batch.replace('#SBATCH --nodes=1', '#SBATCH --nodes=1\n#SBATCH --exclude=galvani-cn213', 1)
    tasks['infra'] = write_control(output/'infra-smoke/control', infra, batch.encode()).as_dict()
    for arm in ARMS:
        lane = REMOTE/'lanes'/arm
        nonce = 'r3-repeat-late-0930-'+arm.lower()
        spec = SlurmJobSpec(task_id=nonce, submission_nonce=nonce, experiment=CAMPAIGN,
            job_name=nonce, campaign_dir=lane, stdout_path=lane/'logs/%j.out',
            stderr_path=lane/'logs/%j.err', result_path=lane/'driver/complete.json',
            source_sha256=source, script_sha256='0'*64, nodes=1, tasks=1, gpus=1,
            cpus=4, memory='32G', time_limit='04:40:00', controller_timeout_seconds=86400,
            **{k: TARGET[k] for k in ('cluster','user','account','partition','qos')})
        batch = render_smoke_batch(spec, remote_python=PYTHON, remote_root=REMOTE/'repo').decode()
        batch = batch[:batch.rfind('\nexec ')]+ '\n'+FLAGS+'exec '+shlex.join([
            PYTHON, '-I', '-B', str(REMOTE/'repo/lab/round3_repeat/driver.py'),
            '--root', str(REMOTE), '--arm', arm])+'\n'
        batch = batch.replace('set -euo pipefail', '#SBATCH --no-requeue\nset -euo pipefail', 1)
        batch = batch.replace('#SBATCH --nodes=1', '#SBATCH --nodes=1\n#SBATCH --exclude=galvani-cn213', 1)
        tasks[arm] = write_control(output/'lanes'/arm/'control', spec, batch.encode()).as_dict()
    deployment = dict(campaign=CAMPAIGN, source_sha256=source, remote_root=str(REMOTE),
                      runtime_python=PYTHON, controller_python='/usr/bin/python3', tasks=tasks)
    (output/'repeat-deployment.json').write_bytes(encoded(deployment))
    with zipfile.ZipFile(output/'source.zip','x',compression=zipfile.ZIP_DEFLATED) as archive:
        for name,data in sorted(members.items()):
            archive.writestr(name,data)
    return deployment


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    print(json.dumps(prepare(parser.parse_args().output), indent=2))

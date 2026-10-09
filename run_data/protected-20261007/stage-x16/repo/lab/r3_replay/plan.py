"""Render controller specs and batch scripts for short Round 3 replay jobs on Galvani.

Each job goes through lab.campaigns.slurm_cli (held submit, durable identity
readback, release, terminal accounting).  Short diagnostic runs only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import secrets
import shlex
from pathlib import Path

from lab.campaigns.slurm_spec import SlurmJobSpec

CLUSTER, USER, ACCOUNT, PARTITION, QOS = 'galvani', 'gfh527', 'gehler', 'a100-galvani', 'normal'
PYTHON = ('/mnt/lustre/work/gehler/gfh527/learn2design/'
          'exp123-gentle-refinement-20260916-235735-fecfe302/venv/bin/python')
SOURCES = ('lab/__init__.py', 'lab/r3_replay/__init__.py', 'lab/r3_replay/seeds.py',
           'lab/r3_replay/variants.py', 'lab/r3_replay/diag.py', 'lab/r3_replay/polish.py',
           'lab/nls/__init__.py', 'lab/nls/phase.py', 'lab/nls/ils.py', 'lab/nls/arm.py', 'lab/nls/lane.py', 'lab/nls/portfolio.py',
           'lab/geometry/__init__.py', 'lab/geometry/coord_scan.py', 'lab/geometry/hessian_probe.py',
           'lab/geometry/second_phase.py', 'lab/geometry/geo_arm.py',
           'lab/submission_clean/__init__.py', 'lab/submission_clean/equivalence.py',
           'lab/submission_clean/arm.py', 'lab/submission_clean/runlocal.py',
           'lab/basins/__init__.py', 'lab/basins/start_potential.py', 'lab/basins/donor_screen.py',
           'lab/reset_age/algorithm.py', 'lab/reset_age/patch.py', 'lab/reset_age/state.py',
           'lab/structgen/__init__.py', 'lab/structgen/mutant_test.py')


def source_sha256(repo: Path, assets: Path) -> str:
    digest = hashlib.sha256()
    for name in SOURCES:
        digest.update(name.encode() + b'\0' + (repo / name).read_bytes())
    digest.update(b'rank4\0' + (assets / 'rank4_compatible.py').read_bytes())
    return digest.hexdigest()


def command_for(spec: SlurmJobSpec, root: Path, kind: str, case: int, variant: str, seconds: int) -> str:
    if kind == 'diag':  # variant 'N.s1' = variant N, optimizer-seed repeat 1
        name, _, repeat = variant.partition('.s')
        return shlex.join([PYTHON, '-m', 'lab.r3_replay.diag', '--case', str(case), '--variant', name,
                           '--seconds', str(seconds), '--assets', str(root / 'assets'),
                           '--out', str(spec.result_path), '--seed-offset', repeat or '0'])
    if kind == 'polish':  # variant names the wave-1 start, e.g. w1-c0-N
        start = root / 'tasks' / variant / 'result.json'
        return shlex.join([PYTHON, '-m', 'lab.r3_replay.polish', '--start', str(start), '--method', 'lbfgsb',
                           '--method', 'adam', '--seconds', str(seconds), '--out', str(spec.result_path)])
    if kind == 'nlsq':  # variant carries the split, seconds the short budget
        return shlex.join([PYTHON, '-m', 'lab.nls.arm', '--case', str(case), '--split', variant,
                           '--seconds', str(seconds), '--assets', str(root / 'assets'),
                           '--out', str(spec.result_path)])
    if kind == 'portfolio':  # variant 'N.4' = optimizer variant N, four segments
        name, segments = variant.split('.')
        return shlex.join([PYTHON, '-m', 'lab.nls.portfolio', '--case', str(case), '--segments', segments,
                           '--variant', name, '--seconds', str(seconds), '--assets', str(root / 'assets'),
                           '--out', str(spec.result_path)])
    if kind == 'nlslane':  # seconds carries the absolute unix cutoff
        return shlex.join([PYTHON, '-m', 'lab.nls.lane', '--root', str(spec.campaign_dir),
                           '--assets', str(root / 'assets'), '--cutoff', str(seconds),
                           '--out', str(spec.result_path)])
    if kind == 'cscan':  # variant names a retained design copied to <root>/starts/<variant>.json
        return shlex.join([PYTHON, '-m', 'lab.geometry.coord_scan', str(root / 'starts' / f'{variant}.json'),
                           '--out', str(spec.campaign_dir / 'scan'), '--chunk', '8', '--mode', 'both',
                           '--result', str(spec.result_path)])
    if kind == 'geo':  # variant names the second-phase method (lab.geometry.second_phase.METHODS)
        return shlex.join([PYTHON, '-m', 'lab.geometry.geo_arm', '--case', str(case), '--method', variant,
                           '--split', '0.25', '--seconds', str(seconds), '--assets', str(root / 'assets'),
                           '--out', str(spec.result_path)])
    if kind == 'equiv':  # clean package vs original N366 on case `case`, `seconds` per arm
        return shlex.join([PYTHON, '-m', 'lab.submission_clean.equivalence', '--n366', str(root / 'n366'),
                           '--clean', str(root / 'clean'), '--zip', str(root / 'package.zip'),
                           '--validator', str(root / 'tools' / 'validate_submission.py'),
                           '--case', str(case), '--seconds', str(seconds), '--out', str(spec.result_path)])
    if kind == 'basin':  # variant 'p128' = pool size; seconds carries the Adam steps per start
        return shlex.join([PYTHON, '-m', 'lab.basins.start_potential', '--clean', str(root / 'clean'),
                           '--case', str(case), '--pool', variant.lstrip('p'), '--steps', str(seconds),
                           '--out', str(spec.result_path)])
    if kind == 'dscreen':  # variant 't4096' = corpus donors screened; seconds carries the Adam steps
        return shlex.join([PYTHON, '-m', 'lab.basins.donor_screen', '--clean', str(root / 'clean'),
                           '--case', str(case), '--top', variant.lstrip('t'), '--steps', str(seconds),
                           '--out', str(spec.result_path)])
    if kind == 'pkg':  # variant '<package dir>[.sN]' under <root>, e.g. 'sh' or 'sh.s1'
        name, _, repeat = variant.partition('.s')
        return shlex.join([PYTHON, '-m', 'lab.submission_clean.arm', '--package', str(root / name),
                           '--case', str(case), '--seconds', str(seconds), '--seed-offset', repeat or '0',
                           '--out', str(spec.result_path)])
    if kind == 'runlocal':  # variant: ZIP under the root; official validator --run-local
        return shlex.join([PYTHON, '-m', 'lab.submission_clean.runlocal', '--validator',
                           str(root / 'tools' / 'validate_submission.py'), '--zip', str(root / variant),
                           '--seconds', str(seconds), '--out', str(spec.result_path)])
    if kind == 'lmtest':  # variant: library JSON under the root [+ '+hr' for v2 arms], seconds: Adam steps
        lib, _, arms = variant.partition('+')
        return shlex.join([PYTHON, '-m', 'lab.structgen.mutant_test', '--library', str(root / lib),
                           '--steps', str(seconds), '--out', str(spec.result_path)] + (['--arms', arms] if arms else []))
    if kind == 'pkgx':  # variant '<package>@<topology seed>@<optimizer seed>' (prospective topologies)
        name, topo, opt = variant.split('@')
        return shlex.join([PYTHON, '-m', 'lab.submission_clean.arm', '--package', str(root / name),
                           '--topology-seed', topo, '--optimizer-seed', opt, '--seconds', str(seconds),
                           '--out', str(spec.result_path)])
    raise ValueError(kind)


def render(spec: SlurmJobSpec, root: Path, kind: str, case: int, variant: str, seconds: int) -> bytes:
    command = command_for(spec, root, kind, case, variant, seconds)
    return (
        '#!/usr/bin/env bash\n'
        f'#SBATCH --job-name={spec.job_name}\n#SBATCH --account={spec.account}\n'
        f'#SBATCH --partition={spec.partition}\n#SBATCH --qos={spec.qos}\n'
        f'#SBATCH --comment={spec.submission_nonce}\n#SBATCH --nodes=1\n#SBATCH --ntasks=1\n'
        f'#SBATCH --gpus={spec.gpus}\n#SBATCH --cpus-per-task={spec.cpus}\n#SBATCH --mem={spec.memory}\n'
        f'#SBATCH --time={spec.time_limit}\n#SBATCH --output={spec.stdout_path}\n'
        f'#SBATCH --error={spec.stderr_path}\n#SBATCH --chdir={spec.campaign_dir}\n'
        'set -euo pipefail\numask 077\n'
        f'export PYTHONPATH={shlex.quote(str(root / "repo"))}\n'
        'nvidia-smi --query-gpu=name,memory.total --format=csv,noheader || true\n'
        f'exec {command}\n'
    ).encode()


def _seconds(limit: str) -> int:
    days, _, clock = limit.rpartition('-')
    h, m, sec = (int(x) for x in clock.split(':'))
    return (int(days) if days else 0) * 86400 + h * 3600 + m * 60 + sec


def plan(out: Path, root: Path, repo: Path, assets: Path, jobs, time_limit: str, wave: str):
    src = source_sha256(repo, assets)
    rows = []
    for kind, case, variant, seconds in jobs:
        task = {'diag': f'{wave}-c{case}-{variant}', 'polish': f'{wave}-{variant}',
                'portfolio': f'{wave}-c{case}-pf{variant}',
                'nlsq': f'{wave}-c{case}-nls', 'nlslane': f'{wave}-nls-lane',
                'cscan': f'{wave}-cscan-{variant}', 'geo': f'{wave}-c{case}-{variant}',
                'equiv': f'{wave}-equiv-c{case}', 'basin': f'{wave}-basin-c{case}-{variant}',
                'dscreen': f'{wave}-dscreen-c{case}-{variant}', 'pkg': f'{wave}-c{case}-{variant}',
                'pkgx': f"{wave}-{variant.replace('@', '-')}",
                'runlocal': f"{wave}-runlocal-{variant.replace('.zip', '')}",
                'lmtest': f"{wave}-lmtest-{variant.replace('.json', '').replace('+', '-')}"}[kind]
        nonce = f'r3d-{task}-{secrets.token_hex(4)}'
        campaign = root / 'tasks' / task
        draft = SlurmJobSpec(
            task_id=task, experiment='R3DIAG-001', submission_nonce=nonce, cluster=CLUSTER, user=USER,
            account=ACCOUNT, partition=PARTITION, qos=QOS, job_name=nonce, campaign_dir=campaign,
            stdout_path=campaign / 'logs' / '%j.out', stderr_path=campaign / 'logs' / '%j.err',
            result_path=campaign / 'result.json', source_sha256=src, script_sha256='0' * 64,
            nodes=1, tasks=1, gpus=1, cpus=2, memory='32G', time_limit=time_limit,
            controller_timeout_seconds=max(12 * 3600, _seconds(time_limit) + 6 * 3600))
        batch = render(draft, root, kind, case, variant, seconds)
        spec = SlurmJobSpec.from_dict({**draft.as_dict(), 'script_sha256': hashlib.sha256(batch).hexdigest()})
        control = out / 'tasks' / task / 'control'
        control.mkdir(parents=True, exist_ok=False)
        (control / 'job.sbatch').write_bytes(batch)
        (control / 'spec.json').write_text(json.dumps(spec.as_dict(), indent=1))
        rows.append(dict(task=task, kind=kind, case=case, variant=variant, seconds=seconds, nonce=nonce))
    (out / f'{wave}-plan.json').write_text(json.dumps(dict(source_sha256=src, jobs=rows), indent=1))
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--assets', type=Path, required=True)
    parser.add_argument('--wave', required=True)
    parser.add_argument('--time-limit', default='01:00:00')
    parser.add_argument('--job', action='append', required=True,
                        help='diag:case:variant:seconds or polish:case:w1-task:seconds')
    args = parser.parse_args()
    jobs = [(k, int(c), v, int(s)) for k, c, v, s in (j.split(':') for j in args.job)]
    for row in plan(args.out, args.root, Path.cwd(), args.assets, jobs, args.time_limit, args.wave):
        print(row)


if __name__ == '__main__':
    main()

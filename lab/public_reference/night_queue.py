"""Dependency-checked overnight chains using the existing durable controller."""
import argparse
import json
from pathlib import Path
import re
from lab.campaigns.slurm_scheduler import SubprocessSlurmScheduler
from lab.campaigns.slurm_cli import run_and_record_outcome
from lab.campaigns.slurm_job_validation import state_is_terminal


class DependentScheduler(SubprocessSlurmScheduler):
    def __init__(self, prerequisite, **kwargs):
        super().__init__(**kwargs)
        self.prerequisite = prerequisite
        if prerequisite['kind'] not in ('afterany', 'afterok'):
            raise ValueError('unsupported dependency')
        if not prerequisite['job_id'].isdigit():
            raise ValueError('invalid predecessor')

    def check_predecessor(self):
        p = self.prerequisite
        row = self.accounting(p['job_id'])
        if row is None or any(getattr(row, k) != p[k] for k in
                              ('cluster', 'user', 'account', 'job_name')):
            raise ValueError('predecessor identity mismatch')
        return row

    def submit_held(self, spec, batch):
        self.check_predecessor()
        directive = f"#SBATCH --dependency={self.prerequisite['kind']}:{self.prerequisite['job_id']}"
        dependencies = [line for line in batch.decode().splitlines()
                        if line.startswith('#SBATCH --dependency')]
        if dependencies != [directive]:
            raise ValueError('batch dependency mismatch')
        return super().submit_held(spec, batch)

    def release(self, job_id):
        prior = self.check_predecessor()
        p = self.prerequisite
        raw = self._command(['scontrol', 'show', 'job', '--oneliner', job_id], None)
        match = re.search(r'(?:^|\s)Dependency=(\S+)', raw)
        expected = f"{p['kind']}:{p['job_id']}"
        dependency = match.group(1) if match else ''
        satisfied = (state_is_terminal(prior.state)
                     and (p['kind'] == 'afterany' or
                          (prior.state == 'COMPLETED' and prior.exit_code == '0:0')))
        if dependency not in (expected, expected+'(unfulfilled)', expected+'(fulfilled)'):
            if dependency != '(null)' or not satisfied:
                raise ValueError('scheduler dependency mismatch; refusing release')
        super().release(job_id)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--spec', type=Path, required=True)
    p.add_argument('--script', type=Path, required=True)
    p.add_argument('--prerequisite', type=Path, required=True)
    p.add_argument('--outcome', type=Path, required=True)
    p.add_argument('--recover', action='store_true')
    args = p.parse_args()
    spec = json.loads(args.spec.read_text())
    prerequisite = json.loads(args.prerequisite.read_text())
    scheduler = DependentScheduler(prerequisite,
        terminal_timeout_seconds=spec['controller_timeout_seconds'])
    row = run_and_record_outcome(args.spec, args.script, args.outcome,
                                 scheduler, recover=args.recover)
    print(json.dumps(row), flush=True)
    if row['status'] != 'success':
        raise SystemExit(1)


if __name__ == '__main__':
    main()

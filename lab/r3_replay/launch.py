"""Same tested Slurm controller lifecycle as lab.campaigns.slurm_cli, with a gentle
60-second terminal poll so several concurrent short jobs do not load slurmctld."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from lab.campaigns.slurm_cli import run_and_record_outcome
from lab.campaigns.slurm_scheduler import SubprocessSlurmScheduler


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--spec', type=Path, required=True)
    parser.add_argument('--script', type=Path, required=True)
    parser.add_argument('--outcome', type=Path, required=True)
    args = parser.parse_args()
    spec = json.loads(args.spec.read_text())
    scheduler = SubprocessSlurmScheduler(terminal_timeout_seconds=int(spec['controller_timeout_seconds']),
                                         poll_seconds=60)
    row = run_and_record_outcome(args.spec, args.script, args.outcome, scheduler)
    print(row.get('status'), row.get('job_id'), row.get('error'))


if __name__ == '__main__':
    main()

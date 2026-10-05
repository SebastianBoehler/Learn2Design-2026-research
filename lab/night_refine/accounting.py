"""Exact allocation identity, resource charges and terminal status."""
import shlex
from lab.followup_wave.transport import ssh
from lab.fresh_panel_fu.retention import TERMINAL

FIELDS = ('JobIDRaw', 'User', 'Account', 'Cluster', 'State', 'ExitCode', 'Elapsed',
          'NodeList', 'Start', 'End', 'AllocTRES', 'ReqTRES', 'Timelimit', 'AllocCPUS', 'ElapsedRaw')
KEYS = ('job_id', 'user', 'account', 'cluster', 'state', 'exit_code', 'elapsed',
        'node', 'start', 'end', 'allocated_tres', 'requested_tres', 'time_limit', 'allocated_cpus', 'elapsed_seconds')


def accounting(job):
    if not isinstance(job, str) or not job.isdigit():
        raise ValueError('invalid exact job')
    raw = ssh(shlex.join(['sacct', '-X', '-n', '-P', '-j', job, '--format='+','.join(FIELDS)])).decode()
    rows = [line.split('|') for line in raw.splitlines() if line.strip()]
    match = [r for r in rows if len(r) == len(KEYS) and r[0] == job]
    if len(match) != 1 or match[0][1:4] != ['gfh527', 'gehler', 'galvani'] or match[0][4] not in TERMINAL:
        raise ValueError(f'no exact terminal accounting for {job}: {rows}')
    return dict(zip(KEYS, match[0], strict=True), raw=raw)

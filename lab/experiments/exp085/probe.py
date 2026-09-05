"""GPU probe runs in an isolated child and exits before workers start."""
import argparse
import os
from pathlib import Path
from lab.campaigns.durable_json import write_json_durable
from . import protocol
from .identity import require_source
from .worker import prepare, runtime


def run(output, source):
    require_source(source)
    if output.exists():
        raise ValueError('existing probe')
    probe = {'source': source, 'status': 'success', 'objective_evaluations': 0,
             'probe_pid': os.getpid(), 'runtime': runtime(),
             'identities': {str(t): prepare(t)[2] for t in protocol.TOPOLOGIES}}
    write_json_durable(output, probe)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--source', required=True)
    run(**vars(p.parse_args()))

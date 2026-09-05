"""Zero-evaluation source/runtime/proposal gate for EXP-084."""
import argparse
from pathlib import Path
from lab.campaigns.durable_json import write_json_durable
from . import protocol
from .identity import require_inputs, require_source
from .shared import prepare, runtime


def probe(output, source):
    require_source(source)
    if output.exists():
        raise ValueError('probe output must be fresh')
    provenance = runtime()
    donors = require_inputs()
    identities = {}
    for index, topology in enumerate(protocol.TOPOLOGIES):
        objective, _, _, identity = prepare(topology, 84101 + index, 84201 + index, donors)
        assert objective.eval_count == 0
        identities[str(topology)] = identity
    row = {'experiment': protocol.EXPERIMENT, 'status': 'success', 'source': source,
           'objective_evaluations': 0, 'runtime': provenance, 'identities': identities}
    write_json_durable(output, row)
    return row


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--source', required=True)
    probe(**vars(p.parse_args()))

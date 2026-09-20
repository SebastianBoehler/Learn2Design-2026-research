"""Admission requires identical public bases and instance-independent initial state."""
import math
import re
import statistics
from lab.campaigns.runtime_provenance import validate_runtime_provenance
from .panel_runtime import compare_runtime
from .protocol import Contract


def validate_numerical(probe):
    try:
        samples = probe['seconds_per_update']
        if (set(samples) != {'True','False'} or any(len(x)!=5 for x in samples.values())
                or any(not math.isfinite(v) or v<=0 for x in samples.values() for v in x)):
            raise ValueError('invalid confirmation numerical timing samples')
        extra = max(0.,statistics.median(samples['True'])-statistics.median(samples['False']))
        if (probe['passed'] is not True or probe['objective_evaluations'] != 0
                or probe['backend'] != 'gpu' or probe['fixed_shape'] != [16,256]
                or not 0 <= probe['maximum_no_reset_error'] <= 1e-14
                or probe['conservative_native_iteration_seconds'] != 1.
                or probe['maximum_fraction'] != .01 or extra > .01
                or probe['extra_seconds'] != extra):
            raise ValueError('confirmation numerical/overhead evidence failed')
    except (KeyError,TypeError) as error:
        raise ValueError('incomplete confirmation numerical evidence') from error


def validate_probes(probes, source, topology, base_hash):
    if len(probes) != 2:
        raise ValueError('confirmation requires both allocation probes')
    opt, proposal = Contract('confirmation').seeds(topology)
    for row in probes:
        validate_runtime_provenance(row['runtime'],expected_evaluator=Contract.EVALUATOR)
        identity = row['identity']
        forks = identity.get('fork_fingerprints',[])
        hashes = [identity.get('population_sha256'),*forks]
        if (len(forks) != 16 or any(not isinstance(x,str) or not re.fullmatch('[0-9a-f]{64}',x)
                                   for x in hashes)):
            raise ValueError('incomplete confirmation population identity')
        validate_numerical(row['numerical_probe'])
        if (row['source'] != source or row['topology'] != topology
                or row['objective_evaluations'] != 0 or row['corpus_overlap'] is not False
                or row['canonical_coverage'] is not True
                or identity['topology_seed'] != topology or identity['base_hash'] != base_hash
                or identity['optimizer_seed'] != opt or identity['proposal_seed'] != proposal):
            raise ValueError('confirmation zero-evaluation probe identity mismatch')
    if probes[0]['identity'] != probes[1]['identity']:
        raise ValueError('confirmation initial proposal state differs')
    return compare_runtime(probes[0]['runtime'],probes[1]['runtime'])

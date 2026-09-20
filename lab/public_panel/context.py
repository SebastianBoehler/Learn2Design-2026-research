"""Public instance reconstruction and immutable package loading, without scoring."""
import importlib.util
import json
import zipfile
from pathlib import Path
from .identity import verify_package
from .protocol import ZIP_PATH, HERE, PAIRS, NOMINAL_SECONDS


def load_entry(directory):
    verify_package()
    directory.mkdir(parents=True, exist_ok=False)
    with zipfile.ZipFile(ZIP_PATH) as archive:
        archive.extractall(directory)
    spec = importlib.util.spec_from_file_location('submission213', directory/'submission.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.MyAlgorithm()


def prepare(run, objective_factory=None):
    from lab.parallel_context import prepare as construct
    topology, optimizer = PAIRS[run-1]
    kwargs = {} if objective_factory is None else dict(objective_factory=objective_factory)
    # Explicit diagnostic key does not consume the optimizer's Objective RNG.
    return construct(topology, optimizer, optimizer, NOMINAL_SECONDS, **kwargs)


def corpus_probe(obj, algorithm):
    import h5py
    assets = Path(algorithm.module.__file__).parent
    with h5py.File(assets/'dataset.h5', 'r') as data:
        donors = {x.decode() if isinstance(x, bytes) else str(x)
                  for x in data['entries']['topology_string'][:]}
    topology = obj.problem_spec['params']['topology']
    if topology in donors:
        raise ValueError('public target overlaps donor corpus')
    index = algorithm.module.WarmStartIndex(assets/'dataset.h5', size=None)
    try:
        eligible = {t for t in index.topo_list if len(t) == len(topology)}
        if not index._key_cache or not eligible.issubset(index._key_cache):
            raise ValueError('canonical donor coverage incomplete')
    finally:
        index.close()
    if obj.eval_count != 0:
        raise ValueError('metadata preparation performed Objective evaluations')
    return dict(corpus_overlap=False, canonical_coverage=True, objective_evaluations=0)


def require_base(run, identity):
    expected = json.loads((HERE/'bases.json').read_text())['cases'][str(run)]['identity']
    fields = ('base_hash','topology_seed','optimizer_seed','proposal_seed')
    if any(expected[k] != identity.get(k) for k in fields):
        raise ValueError('public reconstruction differs from frozen metadata')
    # Random-to-unbounded transforms can differ in last bits on CPU versus GPU.
    # The diagnostic draw is not the native algorithm's actual initial state.
    import re
    hashes = [identity.get('population_sha256'),*identity.get('fork_fingerprints',[])]
    if len(hashes) != 17 or any(not isinstance(h,str) or not re.fullmatch('[0-9a-f]{64}',h) for h in hashes):
        raise ValueError('public diagnostic fingerprints incomplete')


def metadata(output):
    import numpy as np
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
    algorithm = load_entry(output.parent/'metadata-package')
    rows = {}
    for run in range(1, 11):
        obj, _, identity = prepare(run)
        rows[str(run)] = dict(identity=identity, problem_spec=obj.problem_spec,
            bounds=np.asarray(obj.bounds).tolist(),
            optimization_pairs=[list(p) for p in obj.optimization_pairs],
            **corpus_probe(obj, algorithm))
    save(output, dict(cases=rows, numpy=np.__version__,
        official_base_hashes_available=False, objective_evaluations=0))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('output', type=Path)
    metadata(parser.parse_args().output)

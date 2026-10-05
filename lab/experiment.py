"""Local method execution through the public Objective API, without campaign gates."""
from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import importlib
import importlib.metadata
import inspect
import json
import math
from pathlib import Path
import platform
import time
import traceback
import zipfile

from lab.campaigns.durable_json import write_json_durable as save
from lab.experiment_context import prepare
from lab.experiment_scoring import endpoint, objective_trace


def _snapshot(factory, algorithm, output, source_files):
    """Capture entry/harness bytes once; callers include their local helpers/assets."""
    files = [Path(inspect.getfile(factory)), Path(inspect.getfile(type(algorithm))), Path(__file__),
             Path(inspect.getfile(prepare)), Path(inspect.getfile(endpoint)),
             Path(inspect.getfile(save)), *map(Path, source_files)]
    files = list(dict.fromkeys(path.resolve(strict=True) for path in files))
    if any(not path.is_file() for path in files):
        raise ValueError('source_files must contain files, not directories')
    archive = output / 'source.zip'
    members = []
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED) as bundle:
        for index, path in enumerate(files):
            member = f'{index}/{path.name}'
            bundle.write(path, member)
            members.append({'path': str(path), 'member': member})
    with archive.open('rb') as stream:
        fingerprint = hashlib.file_digest(stream, 'sha256').hexdigest()
    return {'archive': archive.name, 'sha256': fingerprint,
            'files': members,
            'scope': 'entry, harness, and explicitly supplied dependencies; not an environment lock'}


def _runtime():
    import jax
    return {'python': platform.python_version(), 'platform': platform.platform(),
            'packages': {name: importlib.metadata.version(name)
                         for name in ('dfbench', 'jax', 'jaxlib', 'numpy')},
            'backend': jax.default_backend(), 'x64': bool(jax.config.jax_enable_x64),
            'devices': [device.device_kind for device in jax.devices()]}


def run(factory, output, *, topology_seed, optimizer_seed, seconds=14400,
        parameters=None, source_files=(), organizer_baseline=None):
    """Construct and run a method; preserve logged science even if optimize fails.

    The algorithm owns initialization, mappings, warmup and start_logging, exactly
    as at submission. This is a local test runner, not a sandbox or job scheduler.
    Parameters are JSON-safe constructor kwargs; the saved factory source owns
    any asset loading. Include local helper modules/assets in source_files.
    """
    if isinstance(seconds, bool) or not math.isfinite(seconds) or seconds <= 0:
        raise ValueError('seconds must be finite and positive')
    parameters = {} if parameters is None else parameters
    if not isinstance(parameters, dict):
        raise ValueError('parameters must be a JSON object of constructor arguments')
    parameters = json.loads(json.dumps(parameters, allow_nan=False))
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    result = {'method': f'{factory.__module__}:{factory.__qualname__}',
              'parameters': parameters, 'budget_seconds': seconds, 'identity': {'topology_seed': topology_seed,
              'optimizer_seed': optimizer_seed}, 'execution': {'status': 'preparing'}}
    obj = None
    started = time.monotonic()
    failure = None
    try:
        algorithm = factory(**deepcopy(parameters))
        result['optimizer'] = f'{type(algorithm).__module__}:{type(algorithm).__qualname__}'
        result['source'] = _snapshot(factory, algorithm, output, source_files)
        result['runtime'] = _runtime()
        obj, identity = prepare(topology_seed, optimizer_seed, seconds,
                                checkpoint_dir=output / 'checkpoints')
        result['identity'] = identity
        save(output / 'result.json', result)
        algorithm.optimize(obj, random_seed=optimizer_seed)
        result['execution'] = {'status': 'returned'}
    except BaseException as error:
        failure = error
        result['execution'] = {'status': 'failed', 'error': traceback.format_exc()}
    result['wall_seconds'] = time.monotonic() - started
    # Persist the Objective-admitted curve before deriving or displaying diagnostics.
    try:
        if obj is not None:
            trace = objective_trace(obj)
            save(output / 'trace.json', {'trace': trace})
            result['eval_count'] = int(obj.eval_count)
            result['scored_seconds'] = float(obj.time_elapsed)
            result['endpoint'] = endpoint(trace, budget_seconds=seconds,
                                          organizer_baseline=organizer_baseline)
            result['evidence'] = {'status': 'recorded', 'trace': 'trace.json'}
        else:
            result['evidence'] = {'status': 'unavailable', 'reason': 'Objective setup failed'}
    except BaseException as error:
        result['evidence'] = {'status': 'failed', 'error': traceback.format_exc()}
        failure = failure or error
    save(output / 'result.json', result)
    if failure is not None:
        raise failure
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('method', help='importable module:class_or_factory returning an optimizer')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--topology-seed', type=int, required=True)
    parser.add_argument('--optimizer-seed', type=int, required=True)
    parser.add_argument('--seconds', type=float, default=14400)
    parser.add_argument('--parameters', type=json.loads, default=None,
                        help='JSON object of method constructor arguments')
    parser.add_argument('--source', dest='source_files', type=Path, action='append', default=[],
                        help='additional local helper/asset to preserve in source.zip (repeatable)')
    args = vars(parser.parse_args())
    module, separator, factory = args.pop('method').partition(':')
    if not separator or not factory:
        parser.error('method must be module:factory')
    constructor = getattr(importlib.import_module(module), factory)
    result = run(constructor, **args)
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == '__main__':
    main()

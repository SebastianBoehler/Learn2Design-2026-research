"""Run one frozen participant in a fresh process and preserve partial evidence."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import signal
import sys
import tempfile
import time
import traceback
import zipfile


def load_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Terminated(RuntimeError):
    pass


def interrupted(signum, frame):
    del frame
    raise Terminated(f'participant received signal {signum}')


def extract(package, directory):
    with zipfile.ZipFile(package) as archive:
        if len(archive.namelist()) != len(set(archive.namelist())):
            raise ValueError('package contains duplicate members')
        for item in archive.infolist():
            target = (directory / item.filename).resolve()
            if not target.is_relative_to(directory) or item.is_dir():
                raise ValueError('unsafe or unexpected package member')
            if (item.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError('package contains a symlink')
        archive.extractall(directory)


def verify_dependencies(directory):
    for name, module in tuple(sys.modules.items()):
        if name == 'lab' or name.startswith('lab.'):
            path = getattr(module,'__file__',None)
            if path is None or not Path(path).resolve().is_relative_to(directory):
                raise ValueError('method dependency escaped extracted package: '+name)


def verify_fork(algorithm, identity):
    fork = algorithm.algorithm.module.source_fork
    if fork['fork_sha256'] != identity['algorithm_fork_sha256']:
        raise ValueError('executed method fork differs from exact package')
    return fork

def configure_method(algorithm, assignment, output):
    method = algorithm.algorithm
    if assignment['qualification'] and hasattr(method, 'set_qualification_mode'):
        method.set_qualification_mode()
    if hasattr(method, 'set_evidence_directory'):
        method.set_evidence_directory(output / 'method-state')


def check_context(public, assignment):
    if any(public[key] != assignment[key] for key in
           ('base_hash', 'topology_seed', 'optimizer_seed')):
        raise ValueError('constructed public identity differs before scoring')


def retain(output, result, observed, algorithm, validation, save, started):
    failure = None
    if observed is not None:
        try:
            observed.flush()
            result['scored_seconds'] = float(observed.time_elapsed)
            result['checkpoint_seconds'] = observed._checkpoint_seconds
            result['eval_count'] = int(observed.eval_count)
            result['endpoint'] = observed._scoring.endpoint(
                validation.read(output / 'trace.json')['trace'],
                budget_seconds=result['assignment']['stop_seconds'])
        except BaseException as error:
            failure = error
            result['retention_error'] = traceback.format_exc()
    if algorithm is not None:
        try:
            method = algorithm.algorithm
            if hasattr(method, 'get_execution_evidence'):
                evidence = method.get_execution_evidence()
                result['method_evidence'] = json.loads(json.dumps(evidence,allow_nan=False))
            if hasattr(method, 'phase_log'):
                result['phase_log'] = method.phase_log
        except BaseException as error:
            failure = failure or error
            result['method_evidence_error'] = traceback.format_exc()
    result['wall_seconds'] = time.monotonic() - started
    save(output / 'result.json', result)
    save(output / 'evidence.json', {'files': validation.file_inventory(output)})
    return failure


def execute(root, assignment_path, output):
    started = time.monotonic()
    root, output = Path(root).resolve(strict=True), Path(output).resolve()
    validation = load_file('final_round_validation', Path(__file__).with_name('validation.py'))
    assignment, source = validation.frozen(root, assignment_path)
    if output != root / 'results' / assignment['arm']:
        raise ValueError('worker output differs from registered arm')
    output.mkdir(parents=True, exist_ok=False)
    os.environ['MPLCONFIGDIR'] = str(output / 'mpl-cache')
    save = load_file('final_round_io', root / 'repo/lab/campaigns/durable_json.py').write_json_durable
    result = dict(assignment=assignment, source_sha256=source, execution={'status':'preparing'})
    save(output / 'result.json', result)
    save(output / 'trace.json', {'trace':[]})
    observed = algorithm = failure = None
    prior = {kind:signal.signal(kind, interrupted) for kind in (signal.SIGTERM, signal.SIGINT)}
    initial_cwd = Path.cwd()
    try:
        if any(name == 'lab' or name.startswith('lab.') for name in sys.modules):
            raise RuntimeError('participant already imported a lab package')
        with tempfile.TemporaryDirectory(prefix='participant-', dir=output) as raw:
            directory = Path(raw).resolve()
            extract(root / f"packages/{assignment['method']}.zip", directory)
            sys.path.insert(0, str(directory))
            os.chdir(directory)
            try:
                submission = load_file('submission', directory / 'submission.py')
                algorithm = submission.MyAlgorithm()
                identity = validation.read(directory / 'SCIENTIFIC_IDENTITY.json')
                if identity['method'] != assignment['method']:
                    raise ValueError('method identity differs from exact package')
                result['scientific_identity'] = identity
                result['execution_fork'] = verify_fork(algorithm,identity)
                verify_dependencies(directory)
                checks = load_file('final_round_runtime', root / 'repo/lab/round3_campaign/runtime.py')
                policy = validation.read(root / 'runtime-policy.json')
                runtime = checks.capture(policy)
                save(output / 'runtime.json', runtime)
                checks.check(runtime, policy)
                validation.check_environment(root, runtime)
                result['runtime_sha256'] = validation.sha(output / 'runtime.json')
                configure_method(algorithm, assignment, output)
                context = load_file('final_round_context', root / 'repo/lab/experiment_context.py')
                scoring = load_file('final_round_scoring', root / 'repo/lab/experiment_scoring.py')
                observe = load_file('final_round_observer', Path(__file__).with_name('observed.py'))
                objective, public = context.prepare(assignment['topology_seed'],
                    assignment['optimizer_seed'], assignment['budget_seconds'],
                    checkpoint_dir=output / 'checkpoints')
                check_context(public, assignment)
                result['identity'] = public
                observed = observe.ObservedObjective(objective, assignment, source, output, save,
                                                      scoring, result['runtime_sha256'])
                save(output / 'result.json', result)
                algorithm.optimize(observed, random_seed=assignment['optimizer_seed'])
                result['returned_at_scored_seconds'] = float(observed.time_elapsed)
                result['execution'] = {'status':'returned'}
                verify_dependencies(directory)
            finally:
                os.chdir(initial_cwd)
                sys.path.remove(str(directory))
    except BaseException as error:
        failure = error
        result['execution'] = dict(status='failed', error=traceback.format_exc())
    finally:
        for kind in prior:
            signal.signal(kind, signal.SIG_IGN)
        try:
            retention_failure = retain(output, result, observed, algorithm, validation, save, started)
            failure = failure or retention_failure
        finally:
            for kind, handler in prior.items():
                signal.signal(kind, handler)
    if failure is not None:
        raise failure
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--assignment', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    execute(args.root, args.assignment, args.output)

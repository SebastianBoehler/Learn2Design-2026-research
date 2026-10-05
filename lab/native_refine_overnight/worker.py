"""Run one frozen N/NR ZIP in an isolated participant; retain all raw outcomes."""
import argparse
from datetime import datetime, timezone
import importlib.util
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


class ObservedObjective:
    """Keep nominal clocks and periodically retain Objective-admitted histories."""

    def __init__(self, objective, assignment, source, output, save, scoring, runtime_sha):
        self.__dict__.update(_objective=objective, _assignment=assignment, _source=source,
            _output=output, _save=save, _scoring=scoring, _next_save=0.0,
            _checkpoint_seconds=0.0, _runtime_sha=runtime_sha)

    def __getattr__(self, name):
        return getattr(self._objective, name)

    def __setattr__(self, name, value):
        if name.startswith('_'):
            object.__setattr__(self, name, value)
        else:
            setattr(self._objective, name, value)

    @property
    def budget_exceeded(self):
        return self._objective.budget_exceeded or self._objective.time_elapsed >= self._assignment['stop_seconds']

    def start_logging(self):
        entry_count = int(self.eval_count)
        if entry_count != 0:
            raise ValueError('evaluations preceded scored start')
        value = self._objective.start_logging()
        self._save(self._output / 'scored-start.json', dict(at=datetime.now(timezone.utc).isoformat(),
            entry_eval_count=entry_count, source_sha256=self._source,
            package_sha256=self._assignment['package_sha256'], assignment=self._assignment,
            runtime_sha256=self._runtime_sha, budget_seconds=float(self.max_time)))
        return value

    def flush(self):
        started = time.monotonic()
        self._save(self._output / 'trace.json', {'trace': self._scoring.objective_trace(self._objective)})
        self._checkpoint_seconds += time.monotonic() - started
        self._next_save = float(self.time_elapsed) + 300

    def _call(self, function, *args, **kwargs):
        value = function(*args, **kwargs)
        if self.time_elapsed >= self._next_save:
            self.flush()
        return value

    def vmap_value_aux(self, *args, **kwargs):
        return self._call(self._objective.vmap_value_aux, *args, **kwargs)

    def vmap_value_and_grad_aux(self, *args, **kwargs):
        return self._call(self._objective.vmap_value_and_grad_aux, *args, **kwargs)


def policy_record(algorithm):
    from lab.public_reference.phases import mechanism_failures
    inner = algorithm.algorithm.inner
    refinement = getattr(inner, 'refinement_evidence', None)
    if refinement is not None:
        refinement = {key: refinement[key] for key in
                      ('method', 'steps', 'candidates', 'evaluated_points', 'seconds')}
    correction = getattr(inner, 'correction_age', None)
    return dict(main_steps=0 if correction is None else int(correction.global_step),
        failures=mechanism_failures(inner.phase_log), phase_log=inner.phase_log,
        refinement=refinement, algorithm_fork=algorithm.algorithm.module.source_fork)


def check_context(public, assignment):
    for key in ('base_hash', 'topology_seed', 'optimizer_seed'):
        if public[key] != assignment[key]:
            raise ValueError('constructed public identity differs before scoring: ' + key)


def retain(output, result, observed, algorithm, validation, save, started):
    """One shared finalization path for returns and failures; preserve partial raw."""
    try:
        if observed is not None:
            observed.flush()
            result['scored_seconds'] = float(observed.time_elapsed)
            result['checkpoint_seconds'] = observed._checkpoint_seconds
            result['eval_count'] = int(observed.eval_count)
            trace = validation.read(output / 'trace.json')['trace']
            result['endpoint'] = observed._scoring.endpoint(trace,
                budget_seconds=result['assignment']['stop_seconds'])
        if algorithm is not None:
            result['policy'] = policy_record(algorithm)
    except BaseException as error:
        result['retention_error'] = traceback.format_exc()
        result['execution']['status'] = 'failed'
        failure = error
    else:
        failure = None
    result['wall_seconds'] = time.monotonic() - started
    save(output / 'result.json', result)
    names = ('result.json', 'runtime.json', 'scored-start.json', 'trace.json')
    save(output / 'evidence.json', {'files': {name: validation.sha(output / name)
                                           for name in names if (output / name).exists()}})
    return failure


def execute(root, assignment_path, output):
    started = time.monotonic()
    root, output = Path(root).resolve(), Path(output).resolve()
    validation = load_file('native_refine_validation', Path(__file__).with_name('validation.py'))
    assignment, source = validation.frozen(root, assignment_path)
    if output != root / 'results' / assignment['arm']:
        raise ValueError('worker output does not match registered arm')
    output.mkdir(parents=True, exist_ok=False)
    os.environ['MPLCONFIGDIR'] = str(output / 'mpl-cache')
    save = load_file('native_refine_io', root / 'repo/lab/campaigns/durable_json.py').write_json_durable
    result = dict(assignment=assignment, source_sha256=source, execution={'status': 'preparing'})
    save(output / 'result.json', result)
    save(output / 'trace.json', {'trace': []})
    observed = algorithm = failure = None
    prior_handlers = {kind: signal.signal(kind, interrupted) for kind in (signal.SIGTERM, signal.SIGINT)}
    try:
        if any(name == 'lab' or name.startswith('lab.') for name in sys.modules):
            raise RuntimeError('participant process already imported a lab package')
        with tempfile.TemporaryDirectory(prefix='participant-', dir=output) as raw:
            directory = Path(raw).resolve()
            extract(root / 'packages' / (assignment['method'] + '.zip'), directory)
            sys.path.insert(0, str(directory))
            os.chdir(directory)
            try:
                submission = load_file('submission', directory / 'submission.py')
                algorithm = submission.MyAlgorithm()
                identity = validation.read(directory / 'SCIENTIFIC_IDENTITY.json')
                if (identity['method'] != assignment['method']
                        or algorithm.algorithm.module.source_fork['fork_sha256'] != identity['algorithm_fork_sha256']):
                    raise ValueError('executed method fork differs from exact package')
                for name, module in tuple(sys.modules.items()):
                    if name == 'lab' or name.startswith('lab.'):
                        if not Path(module.__file__).resolve().is_relative_to(directory):
                            raise ValueError('method dependency escaped extracted package')
                runtime_checks = load_file('native_refine_runtime', root / 'repo/lab/round3_campaign/runtime.py')
                runtime = runtime_checks.capture(validation.read(root / 'runtime-policy.json'))
                save(output / 'runtime.json', runtime)
                runtime_checks.check(runtime, validation.read(root / 'runtime-policy.json'))
                result['runtime_sha256'] = validation.sha(output / 'runtime.json')
                context = load_file('native_refine_context', root / 'repo/lab/experiment_context.py')
                scoring = load_file('native_refine_scoring', root / 'repo/lab/experiment_scoring.py')
                objective, public = context.prepare(assignment['topology_seed'],
                    assignment['optimizer_seed'], assignment['budget_seconds'],
                    checkpoint_dir=output / 'checkpoints')
                result['identity'] = public
                check_context(public, assignment)
                observed = ObservedObjective(objective, assignment, source, output, save, scoring,
                                             result['runtime_sha256'])
                save(output / 'result.json', result)
                algorithm.optimize(observed, random_seed=assignment['optimizer_seed'])
                result['returned_at_scored_seconds'] = float(observed.time_elapsed)
                result['execution'] = {'status': 'returned'}
            finally:
                os.chdir(root)
                sys.path.remove(str(directory))
    except BaseException as error:
        failure = error
        result['execution'] = dict(status='failed', error=traceback.format_exc())
    finally:
        for kind in prior_handlers:
            signal.signal(kind, signal.SIG_IGN)
        try:
            retention_failure = retain(output, result, observed, algorithm, validation, save, started)
            failure = failure or retention_failure
        finally:
            for kind, prior in prior_handlers.items():
                signal.signal(kind, prior)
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

"""One local scored process; external allocation/watchdog and launch remain separate."""
import argparse
import importlib.metadata
import json
import math
from pathlib import Path

from lab.campaigns.durable_json import write_json_durable as save
from lab.experiment import run
from lab.experiment_scoring import endpoint
from lab.public_reference.phases import mechanism_failures
from lab.public_reference.screen_audit import install
from .methods import build, source_files
from .recording import RecordedObjective, diagnostic_failure


class RecordedMethod:
    def __init__(self, *, package, method, directory, stop_seconds):
        self.algorithm = build(package=package, method=method)
        self.directory = Path(directory)
        self.stop_seconds = stop_seconds
        self.record = dict(method=method, algorithm_source=self.algorithm.module.source_fork,
                           checkpoint_seconds=0.0, stop_seconds=stop_seconds,
                           dependencies={name: importlib.metadata.version(name) for name in
                                         ('h5py', 'scipy', 'jaxtyping', 'differometor')})

    def optimize(self, objective, random_seed=None):
        install(self.algorithm, self.directory / 'method.json', self.record)
        observed = RecordedObjective(objective, self.directory, self.algorithm,
                                     self.record, self.stop_seconds)
        try:
            return self.algorithm.optimize(observed, random_seed=random_seed)
        finally:
            observed.flush()
            failures = mechanism_failures(self.algorithm.phase_log)
            save(self.directory / 'policy-execution.json', {
                'status': 'method_failed' if failures else 'as_declared', 'failures': failures,
            })
            # Diagnostics are retained separately; they do not erase a valid endpoint.
            try:
                self.record['mechanism_failures'] = failures
                correction = getattr(self.algorithm, 'correction_age', None)
                if correction is not None:
                    self.record['correction_age'] = correction.report()
                save(self.directory / 'mechanism.json', self.record)
            except Exception:
                diagnostic_failure(self.directory)


def execute(*, package, method, output, topology_seed, optimizer_seed, stop_seconds=14400):
    if not math.isfinite(stop_seconds) or not 0 < stop_seconds <= 14400:
        raise ValueError('stop_seconds must be in (0, 14400]')
    # User-reserved case; campaign sampling is separate from generic API eligibility.
    if topology_seed == 428:
        raise ValueError('topology seed 428 remains reserved')
    output = Path(output).resolve()
    result = run(RecordedMethod, output, topology_seed=topology_seed,
                 optimizer_seed=optimizer_seed, seconds=14400,
                 parameters=dict(package=str(Path(package).resolve()), method=method,
                                 directory=str(output), stop_seconds=stop_seconds),
                 source_files=source_files(package))
    result['policy_execution'] = json.loads((output / 'policy-execution.json').read_text())
    save(output / 'result.json', result)
    trace = json.loads((output / 'trace.json').read_text())['trace']
    save(output / 'horizon.json', {
        'nominal_seconds': 14400, 'requested_stop_seconds': stop_seconds,
        'actual_scored_seconds': result['scored_seconds'],
        'kind': 'full' if stop_seconds == 14400 else 'mechanics_prefix',
        'endpoint': endpoint(trace, budget_seconds=stop_seconds),
    })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, required=True)
    parser.add_argument('--method', choices=('S', 'N', 'C', 'R', 'U'), required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--topology-seed', type=int, required=True)
    parser.add_argument('--optimizer-seed', type=int, required=True)
    parser.add_argument('--stop-seconds', type=float, default=14400)
    args = vars(parser.parse_args())
    print(json.dumps(execute(**args), indent=2, allow_nan=False))


if __name__ == '__main__':
    main()

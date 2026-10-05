"""Disable SG probes while retaining its exact native hooks and global clock."""
from lab.final_round_sg.algorithm import Algorithm as SparseAlgorithm, load as sparse_load
from lab.final_round_sg.policy import Policy as SparsePolicy
from lab.final_round_sg import records


class Policy(SparsePolicy):
    """Only observe hook/threshold execution; perform no model or archive work."""

    def __init__(self, directory, source, qualification=False):
        super().__init__(directory, source, qualification)
        self.boundary_calls = 0
        self.update_calls = 0

    def boundary(self, obj, algorithm, X, m, v, best_x, best_merit, selected,
                 key, step, chunk_size):
        self.boundary_calls += 1
        elapsed = float(obj.time_elapsed)
        while self.next_event < len(self.thresholds) and elapsed >= self.thresholds[self.next_event]:
            self.skipped.append(dict(threshold=self.thresholds[self.next_event],
                                     seconds=elapsed, global_step=int(step),
                                     reason='preregistered_probe_disabled'))
            self.next_event += 1
        return X, m, v

    def next_update(self, *args):
        self.update_calls += 1

    def report(self):
        return dict(method='NP', qualification=self.qualification,
                    mechanism_executed=self.boundary_calls > 0 and self.update_calls > 0,
                    probe_disabled=True, events_attempted=0, actual_models=0,
                    actual_trials=0, accepted=0, actual_probe_seconds=0.,
                    boundary_calls=self.boundary_calls, update_calls=self.update_calls,
                    effective_thresholds=list(self.thresholds), skipped_probes=self.skipped,
                    pending_next_update=False, next_updates=[], source=self.source,
                    evidence_directory=str(self.directory))

    def finalize(self, obj):
        del obj
        self.directory.mkdir(parents=True, exist_ok=False)
        records.json_file(self.directory/'summary.json', self.report())


class Algorithm(SparseAlgorithm):
    """Install the instance-owned disabled policy into the unchanged SG fork."""

    def get_execution_evidence(self):
        if self._policy is None:
            return dict(method='NP', qualification=self._qualification,
                        mechanism_executed=False, probe_disabled=True, events_attempted=0)
        return self._policy.report()

    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        if kwargs or init_params is not None:
            raise ValueError('NP does not accept undeclared init/resume/overrides')
        if self._evidence_directory is None:
            raise ValueError('NP requires an explicit evidence directory')
        if self._evidence_directory.exists():
            raise FileExistsError('NP evidence directory must be new')
        self.inner = self.module.ParallelAdamSubmission()
        self.used = True
        self._policy = Policy(self._evidence_directory, self.module.source_fork, self._qualification)
        self.inner._sg = self._policy
        try:
            return self.inner.optimize(objective, random_seed=random_seed)
        finally:
            self._policy.finalize(objective)


def load(path):
    parent = sparse_load(path)
    parent.module.source_fork = dict(parent.module.source_fork, method='NP',
        probe_disabled=True,
        wrapper_changes=['retained SG boundary and next-update hooks',
                         'disable physics model, trials, insertion and archive refresh'],
        correction_policy='inherited N global scalar correction; no child insertion')
    return Algorithm(parent.module)

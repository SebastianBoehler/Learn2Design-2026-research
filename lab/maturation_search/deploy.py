"""Two successor lanes; shared remote prefix/empty directories add no jobs."""
import fcntl
import json
from lab.campaigns.durable_json import write_json_durable as save
from lab.landscape_search import deploy as shared
from lab.landscape_search.binding import hooks
from .protocol import ROOT, RUN, EXPERIMENT, PREDECESSOR_SOURCE, PREDECESSOR_JOBS
from .predecessors import verify as verify_predecessors
from .plan import prepare, smoke_parent

DISPATCH_ORDER = (0, 1)
ESTIMATED_GPU_HOURS = 2 * (4 + 35 / 60) + 2 * 5 / 60


def authorized():
    row = json.loads((RUN/'authorization.json').read_text())
    expected = dict(experiment=EXPERIMENT, science_arms=2, topologies=[423, 424],
        seconds=14400, maximum_concurrency=2, maximum_combined_concurrency=3,
        ssh_alias='mlcloud-galvani',
        cluster='galvani', user='gfh527', account='gehler', partition='a100-galvani',
        qos='normal', no_automatic_expansion=True, no_heartbeat=True,
        predecessor_jobs=list(PREDECESSOR_JOBS), predecessor_source=PREDECESSOR_SOURCE)
    if any(row.get(key) != value for key, value in expected.items()):
        raise ValueError('exact maturation authorization differs')
    return row


def reserve(row):
    """Account only this successor schedule; preserve all existing reservations."""
    with (ROOT/'run_data/round2/usage.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        path = ROOT/'lab/round2_usage.json'
        usage = json.loads(path.read_text())
        existing = usage.setdefault('active_allocations', [])
        same = [r for r in existing if r.get('experiment') == EXPERIMENT]
        if same and any(r['source'] != row['source'] or r['remote_root'] != row['remote_root'] for r in same):
            raise ValueError('another maturation schedule already reserved')
        reservation = dict(experiment=EXPERIMENT, provider='MLCloud-Galvani',
            source=row['source'], remote_root=row['remote_root'],
            estimated_allocation_gpu_hours=ESTIMATED_GPU_HOURS,
            authorization_basis='User approved two parallel full4h MATURE arms after exact RELAX424/EXCHANGE423 predecessors',
            science_arms=2, scored_seconds_per_arm=14400, maximum_new_concurrency=2,
            maximum_combined_concurrency=3,
            concurrency_scope='Two replacement lanes after their paired predecessors, plus existing third lane',
            predecessor_source=PREDECESSOR_SOURCE, predecessor_jobs=list(PREDECESSOR_JOBS),
            jobs=row['jobs'])
        usage['active_allocations'] = [r for r in existing if r.get('experiment') != EXPERIMENT] + [reservation]
        save(path, usage)


def validate_plan(target, spec, source, parent):
    with hooks([(shared, 'EXPERIMENT', EXPERIMENT)]):
        return shared.validate_plan(target, spec, source, parent)


def deploy():
    checked = {}
    original_preflight = shared.preflight
    def scoped_preflight(local):
        original_preflight(local)
        checked.update(verify_predecessors(local))
    def parent(index, dispatched):
        return smoke_parent(index, checked)
    # Bind only this new campaign in this process. Frozen source files are untouched.
    # Shared directory scaffolding includes unused lane2/3 directories, never jobs.
    # The shared remote nonce prefix is retained; exact experiment identity differs.
    with hooks([(shared, 'ROOT', ROOT), (shared, 'RUN', RUN),
                (shared, 'EXPERIMENT', EXPERIMENT),
                (shared, 'DISPATCH_ORDER', DISPATCH_ORDER),
                (shared, 'authorized', authorized), (shared, 'reserve', reserve),
                (shared, 'prepare', prepare), (shared, 'smoke_parent', parent),
                (shared, 'preflight', scoped_preflight)]):
        return shared.deploy()


if __name__ == '__main__':
    deploy()

"""One prospectively gated full-budget pair after the immutable short pilot."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.identity import package, verify
from .coordinator import assess

PILOT = Path('/mnt/lustre/work/gehler/gfh527/learn2design/stalled-chains-20260920-124424-8e5de48c')
PILOT_SOURCE = '8e5de48ce8a1b7343eccfbb07dd10dddb8dc9bbf441655376af7b87ea2007a30'
DEADLINE = datetime(2026, 9, 21, 1, tzinfo=timezone.utc)


def select_followup(rows, remaining):
    summary = assess(rows)
    if remaining < 8*3600+20*60:
        return dict(run=False, reason='insufficient time for complete pair', pilot=summary)
    if (not summary['mechanism_activated']
            or any(p['applied'] and p['followup_seconds'] < 600 for p in summary['pairs'])):
        return dict(run=False, reason='inactive or incomplete mechanism', pilot=summary)
    if (summary['mean_candidate_minus_native'] > .05
            or max(p['candidate_minus_native'] for p in summary['pairs']) > .15):
        return dict(run=False, reason='gross early harm gate', pilot=summary)
    topology = next(p['topology'] for p in summary['pairs'] if p['applied'])
    return dict(run=True, topology=topology, reason='valid activated bounded pilot', pilot=summary)


def validated_row(directory):
    raw = (directory/'result.json').read_bytes()
    valid = json.loads((directory/'validated.json').read_text())
    if hashlib.sha256(raw).hexdigest() != valid['result_sha256']:
        raise ValueError('result bytes differ from validation')
    row = json.loads(raw)
    if row['source'] != valid['source'] or row['assignment'] != valid['assignment']:
        raise ValueError('result identity differs')
    for name, digest in row['files'].items():
        if Path(name).name != name or hashlib.sha256((directory/name).read_bytes()).hexdigest() != digest:
            raise ValueError('raw scientific evidence changed')
    return row


def pilot_rows():
    from lab.campaigns.slurm_scheduler import SubprocessSlurmScheduler
    identity = json.loads((PILOT/'science/identity.json').read_text())
    if (identity['job_id'] != '2900124' or identity['source_sha256'] != PILOT_SOURCE
            or identity['cluster'] != 'galvani' or identity['user'] != 'gfh527'
            or identity['account'] != 'gehler' or verify(PILOT) != PILOT_SOURCE):
        raise ValueError('exact pilot identity differs')
    accounting = SubprocessSlurmScheduler().accounting('2900124')
    if accounting is None or any(getattr(accounting, k) != identity[k]
                                for k in ('user','account','cluster','job_name')):
        raise ValueError('pilot accounting identity differs')
    if accounting.state != 'COMPLETED' or accounting.exit_code != '0:0':
        return None
    rows = [validated_row(PILOT/'arms'/str(i)) for i in range(6)]
    if any(row['source'] != PILOT_SOURCE for row in rows):
        raise ValueError('pilot result source differs')
    return rows


def case(root, index):
    plan = json.loads((root/'overnight-plan.json').read_text())
    if not plan['run'] or index not in (0,1) or plan['topology'] not in (402,408):
        raise ValueError('unregistered overnight arm')
    topology = plan['topology']
    return dict(topology_seed=topology, method=('P','N')[index],
        optimizer_seed=180101+int(topology==408), proposal_seed=181101+int(topology==408),
        stop_seconds=14400, nominal_seconds=14400)


def run(root):
    source = verify(root)
    identity = json.loads((root/'science/identity.json').read_text())
    if identity['source_sha256'] != source or identity['job_id'] != os.environ['SLURM_JOB_ID']:
        raise ValueError('overnight allocation differs')
    rows = pilot_rows()
    decision = (dict(run=False, reason='pilot not successfully completed') if rows is None
                else select_followup(rows, (DEADLINE-datetime.now(timezone.utc)).total_seconds()))
    frozen(root/'overnight-plan.json', decision)
    if not decision['run']:
        frozen(root/'science/result.json', dict(status='skipped', source=source, **decision))
        return
    shutil.copyfile(PILOT/'submission213.zip', root/'submission213.zip')
    package(root)
    full = []
    for index in (0,1):
        subprocess.run([sys.executable, '-m', 'lab.stalled_chains.overnight_worker',
                        '--root', str(root), '--index', str(index)], check=True)
        full.append(validated_row(root/'arms'/str(index)))
    candidate, native = full
    if (candidate['identity'] != native['identity'] or any(
        candidate['screen_audit']['screens'][0]['arrays']['candidates'] !=
        row['screen_audit']['screens'][0]['arrays']['candidates'] for row in full)):
        raise ValueError('full pair input identity differs')
    delta = candidate['loss']-native['loss']
    frozen(root/'science/result.json', dict(status='success', source=source,
        topology=decision['topology'], candidate_loss=candidate['loss'], native_loss=native['loss'],
        candidate_minus_native=delta, full_budget=True, fresh_evidence=False,
        propose_broader_replicates=delta<=-.01, promotion_authorized=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    run(parser.parse_args().root)

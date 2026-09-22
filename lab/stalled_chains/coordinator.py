"""GPU-free sequential supervisor; failure ends this bounded pilot."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.probe_allocation.identity import package, verify
from .worker import assignment


def assess(rows):
    if len(rows) != 6 or any(r['status'] != 'success' for r in rows):
        raise ValueError('pilot incomplete')
    pairs = []
    for topology in (402, 408):
        arms = {r['method']: r for r in rows if r['assignment']['topology_seed'] == topology}
        if set(arms) != {'N', 'P', 'S'}:
            raise ValueError('missing pilot comparator')
        if len({r['identity']['base_hash'] for r in arms.values()}) != 1:
            raise ValueError('paired bases differ')
        pools = [r['screen_audit']['screens'][0]['arrays']['candidates'] for r in arms.values()]
        if any(p != pools[0] for p in pools[1:]):
            raise ValueError('paired full initial pools differ')
        delta = arms['P']['loss'] - arms['N']['loss']
        sub = arms['P']['loss'] - arms['S']['loss']
        decision = arms['P']['intervention']
        follow = arms['P']['followup']
        observed = follow[-1]['seconds'] - decision['seconds']
        pairs.append(dict(topology=topology, candidate_minus_native=delta,
            candidate_minus_submission=sub, applied=decision['applied'],
            followup_seconds=observed, selected_starts_equal=
            arms['P']['screen_audit']['selected_starts']['arrays'] ==
            arms['N']['screen_audit']['selected_starts']['arrays']))
    dn = sum(p['candidate_minus_native'] for p in pairs)/2
    ds = sum(p['candidate_minus_submission'] for p in pairs)/2
    active = any(p['applied'] for p in pairs)
    valid = all(not p['applied'] or p['followup_seconds'] >= 600 for p in pairs)
    return dict(pairs=pairs, mean_candidate_minus_native=dn,
        mean_candidate_minus_submission=ds, mechanism_activated=active,
        propose_full_budget_repeat=valid and active and dn <= -.01 and ds <= 0
        and max(p['candidate_minus_native'] for p in pairs) <= .05,
        successor_authorized=False, fresh_evidence=False, full_budget=False)


def run(root):
    source = verify(root)
    runtime = json.loads((root/'repo/lab/correlated_proposals/runtime.json').read_text())
    predecessor = Path(runtime['python']).parents[2]
    archive = predecessor/'submission213.zip'
    # Immutable input copy/extraction runs inside this allocation, not on login.
    shutil.copyfile(archive, root/'submission213.zip')
    package(root)
    rows = []
    for index in range(6):
        subprocess.run([sys.executable, '-m', 'lab.stalled_chains.worker',
                        '--root', str(root), '--index', str(index)], check=True)
        directory = root/'arms'/str(index)
        raw = (directory/'result.json').read_bytes()
        valid = json.loads((directory/'validated.json').read_text())
        if (valid['source'] != source or valid['assignment'] != assignment(index)
                or valid['result_sha256'] != hashlib.sha256(raw).hexdigest()):
            raise ValueError('arm validation/source mismatch')
        rows.append(json.loads(raw))
    frozen(root/'science/result.json', dict(source=source, status='success', **assess(rows)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, required=True)
    run(parser.parse_args().root)

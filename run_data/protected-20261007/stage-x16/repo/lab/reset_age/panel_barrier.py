"""Bounded cross-allocation synchronization, invoked only after public logging starts."""
import json
from pathlib import Path
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as save
from .panel_context import read_context, wait_for
from .panel_pair import validate_pair
from .panel_probes import validate_probes
from .panel_schedule import assignment, require_remaining, timestamp, validate_starts


def validated_history(root, index, source, bases, *, retained_from=None):
    history = []
    for previous in range(index):
        directories = {lane:root/'blocks'/str(previous)/lane for lane in ('a','b')}
        markers = [json.loads((directory/'paired-validation.json').read_text())
                   for directory in directories.values()]
        topology, _ = assignment('a',previous)
        result = validate_pair(directories,source,topology,bases[topology],retained_from=retained_from)
        if markers != [result,result]:
            raise ValueError('prior confirmation pair validation differs from raw evidence')
        later = max(timestamp(x) for x in result['scoring_starts'].values())
        if result['observed_transition_seconds'] != transitions(history,later):
            raise ValueError('confirmation observed transitions differ from full endpoints')
        history.append(result)
    return history


def transitions(history, current_start):
    starts = [max(timestamp(x) for x in row['scoring_starts'].values()) for row in history]
    starts.append(timestamp(current_start))
    values = [(starts[i+1]-timestamp(row['ended_at'])).total_seconds()
              for i,row in enumerate(history)]
    if any(value < 0 for value in values):
        raise ValueError('confirmation blocks overlap an unfinished prior pair')
    return values


def coordinate(context_path, source, topology, method, job_id, bases, started_at):
    own = read_context(context_path,source,topology,method,job_id)
    root, index, lane = Path(own['root']), own['index'], own['lane']
    history = validated_history(root,index,source,bases)
    directory = context_path.parent
    start = dict(own,job_id=job_id,scoring_started_at=started_at)
    save(directory/'scored-start.json',start)
    peer_lane = 'b' if lane=='a' else 'a'
    peer_directory = root/'blocks'/str(index)/peer_lane
    peer = wait_for(peer_directory/'scored-start.json',root,300)
    _, peer_method = assignment(peer_lane,index)
    peer_context = read_context(peer_directory/'confirmation-context.json',source,
                                topology,peer_method,peer['job_id'])
    if peer != dict(peer_context,job_id=peer['job_id'],scoring_started_at=peer['scoring_started_at']):
        raise ValueError('peer scored-start identity mismatch')
    starts = {lane:start,peer_lane:peer}
    skew = validate_starts(started_at,peer['scoring_started_at'])
    later = max(timestamp(row['scoring_started_at']) for row in starts.values())
    gaps = transitions(history,later)
    require_remaining(index,later,gaps)
    probes = [json.loads((root/'blocks'/str(index)/key/'runtime_probe.json').read_text())
              for key in ('a','b')]
    compatibility = validate_probes(probes,source,topology,bases[topology])
    return dict(source=source,index=index,starts=starts,start_skew_seconds=skew,
                compatibility=compatibility,observed_transition_seconds=gaps)

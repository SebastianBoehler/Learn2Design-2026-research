"""Reconstruct both full endpoints before admitting a subsequent crossover block."""
from datetime import timedelta
import hashlib
import json
from pathlib import Path
from lab.public_reference.analysis import validate
from lab.public_reference.identity import HERE
from .observations import compare_pair, verify_screen
from .panel_context import read_starts
from .panel_probes import validate_probes
from .panel_schedule import assignment, require_remaining, timestamp, validate_starts
from .protocol import DEADLINE


def validate_pair(directories, source, topology, base_hash, *, retained_from=None):
    if set(directories) != {'a','b'}:
        raise ValueError('confirmation requires both lanes')
    if any(directory.resolve() != directory.absolute() for directory in directories.values()):
        raise ValueError('confirmation block directory must not redirect retained evidence')
    index = topology-1000001
    probes = [json.loads((directories[lane]/'runtime_probe.json').read_text()) for lane in ('a','b')]
    compatibility = validate_probes(probes,source,topology,base_hash)
    original = json.loads((HERE/'assets.json').read_text())['rank4_compatible.py']
    raw_rows, rows, starts, ends, hashes = {}, {}, {}, [], {}
    for lane,probe in zip(('a','b'),probes):
        directory = directories[lane]
        _, method = assignment(lane,index)
        summary = json.loads((directory/'summary.json').read_text())
        if summary.get('status') != 'success':
            raise ValueError('confirmation arm did not complete successfully')
        path = directory/'raw'/f'{method}-result.json'
        row = json.loads(path.read_text())
        if row['topology'] != topology or row['method'] != method:
            raise ValueError('confirmation arm assignment mismatch')
        audit = row['screen_audit']
        if verify_screen(row,path,original) != audit['validation']:
            raise ValueError('confirmation screen validation differs')
        if (audit['screens'][0]['arrays']['candidates']['shape'][0] != 1024
                or audit['selected_starts']['arrays']['candidates']['shape'][0] != 16):
            raise ValueError('confirmation screen or population count differs')
        result = validate(row,probe,source,age_stage='confirmation')
        if summary['source'] != source or summary['rows'] != [result] or summary['failures']:
            raise ValueError('confirmation summary disagrees with raw endpoint')
        raw_rows[method], rows[method] = row, result
        starts[lane] = row['scoring_started_at']
        ends.append(timestamp(starts[lane])+timedelta(seconds=row['scored_seconds']))
        files = [path,directory/'runtime_probe.json',directory/'summary.json']
        files += [path.parent/record['file'] for record in [*audit['screens'],audit['selected_starts']]]
        for file in files:
            hashes[lane+'/'+str(file.relative_to(directory))] = hashlib.sha256(file.read_bytes()).hexdigest()
    skew = validate_starts(starts['a'],starts['b'])
    records = read_starts(directories,source,topology,retained_from=retained_from)
    gaps = None
    for lane in ('a','b'):
        _, method = assignment(lane,index)
        proof = raw_rows[method].get('panel_coordination',{})
        if (proof.get('source') != source or proof.get('index') != index
                or proof.get('starts') != records or proof.get('compatibility') != compatibility
                or proof.get('start_skew_seconds') != skew
                or records[lane]['scoring_started_at'] != starts[lane]):
            raise ValueError('confirmation scored coordination proof missing or inconsistent')
        observed = proof.get('observed_transition_seconds',[])
        if len(observed) != index or gaps is not None and gaps != observed:
            raise ValueError('confirmation transition proof mismatch')
        gaps = observed
        for name in ('confirmation-context.json','scored-start.json'):
            hashes[lane+'/'+name] = hashlib.sha256((directories[lane]/name).read_bytes()).hexdigest()
    evidence_root = directories['a'].absolute().parents[2] if retained_from is not None else Path(records['a']['root'])
    jobs = evidence_root/'jobs.json'
    hashes['jobs.json'] = hashlib.sha256(jobs.read_bytes()).hexdigest()
    require_remaining(index,max(timestamp(x) for x in starts.values()),gaps)
    if max(ends) > timestamp(DEADLINE):
        raise ValueError('confirmation endpoint exceeded absolute deadline')
    return dict(source=source,topology=topology,index=index,rows=rows,
        delta=rows['rank4_reset_age']['loss']-rows['rank4']['loss'],
        scoring_starts=starts,start_skew_seconds=skew,ended_at=max(ends).isoformat(),
        compatibility=compatibility,paired_screen=compare_pair(raw_rows),
        observed_transition_seconds=gaps,evidence_sha256=hashes,promotion_authorized=False)

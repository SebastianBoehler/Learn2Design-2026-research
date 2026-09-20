"""Rebuild EXP109's complete raw decision before admitting the submission comparison."""
import hashlib
import json
from pathlib import Path
from lab.analysis.frozen_python import run
from lab.public_reference.identity import ROOT
from .submission_prerequisite import CODE
from .analysis import advancement

ORIGIN=Path(__file__).with_name('submission-origin.json')



def require_science():
    origin=json.loads(ORIGIN.read_text())
    for name,digest in origin['scientific_files'].items():
        if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=digest:
            raise ValueError('candidate scientific source differs from EXP109: '+name)
    if hashlib.sha256((ROOT/'run_data/exp092/reference/control.py').read_bytes()).hexdigest()!=origin['comparator_source_sha256']:
        raise ValueError('submission48 comparator source changed')
    return origin


def decision(results):
    import math
    if len(results)!=2 or {r['topology'] for r in results}!={387,388}:
        raise ValueError('both exact development groups required')
    deltas=[]; native=[]; candidates=[]
    for result in sorted(results,key=lambda row:row['topology']):
        rows=result['rows'];losses={row['method']:row['loss'] for row in rows}
        if len(rows)!=2 or set(losses)!={'rank4','rank4_mixed_age'}:
            raise ValueError('both complete methods required')
        a,b=losses['rank4'],losses['rank4_mixed_age']
        if not all(math.isfinite(x) for x in (a,b)) or a<=0:
            raise ValueError('reference floor needs finite losses and positive native')
        native.append(a);candidates.append(b);deltas.append(b-a)
    ratios=[b/a for a,b in zip(native,candidates)]
    mean_ratio=sum(candidates)/sum(native)
    if mean_ratio>1.10 or max(ratios)>1.20:
        raise ValueError('candidate fails prospective reference-performance floor')
    return dict(reference_floor_passed=True,mean_ratio=mean_ratio,ratios=ratios,
                deltas=deltas,development_gate_passed=advancement(deltas,'mixed-development'))


def require_development(capture, expected_sha256):
    origin=require_science()
    if hashlib.sha256(capture.read_bytes()).hexdigest()!=expected_sha256:
        raise ValueError('development capture differs from freeze')
    records=json.loads(capture.read_text());results=[]
    if len(records)!=2 or {r['deployment']['topology'] for r in records}!={387,388}:
        raise ValueError('both exact development captures required')
    for record in records:
        d=record['deployment'];expected=origin['deployments'][str(d['topology'])]
        if d!=expected or d['source']!=origin['source'] or d['stage']!='mixed-development':
            raise ValueError('development deployment identity differs')
        local=Path(d['local_root'])
        result=run(local/'source.tar.gz',json.loads((local/'source-manifest.json').read_text()),
                   d['archive_sha256'],CODE,[record['capture'],json.dumps(d)])
        results.append(json.loads(result.stdout))
    return dict(source=origin['source'],results=results,**decision(results))

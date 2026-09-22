"""One projected policy on two reused topologies; exactly two full scored arms."""
from pathlib import Path
import math
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'run_data/projected-search'
EXPERIMENT='PROJECTED-SEARCH-003'
SCIENCE_LIMIT='04:35:00'
BASELINE_SOURCE='bc84f727f8409a9fd489daeb54d45f3889f4f1a26ddcd900af474b751cf11eab'


def assignment(index):
    if type(index) is not int or not 0<=index<2:raise ValueError('unregistered projected arm')
    method,topology=(('SPG',423),('SPG',424))[index]
    return dict(index=index,method=method,topology_seed=topology,optimizer_seed=199682+topology,
                proposal_seed=200682+topology,seconds=14400)


def comparison(rows,controls):
    if len(rows)!=2:raise ValueError('incomplete projected panel')
    if sorted(r['assignment']['index'] for r in rows)!=list(range(2)):raise ValueError('duplicate or missing arm')
    for row in rows:
        if row['assignment'] != assignment(row['assignment']['index']) or not math.isfinite(row['loss']):
            raise ValueError('invalid projected result identity or loss')
    results={}
    for method in ('SPG',):
        selected=[r for r in rows if r['assignment']['method']==method]
        effects=[r['loss']-controls[str(r['assignment']['topology_seed'])]['loss'] for r in selected]
        results[method]=dict(deltas=effects,mean_delta=sum(effects)/2,worst_harm=max(effects),
            supports_fresh_panel=sum(effects)/2<=-.01 and max(effects)<=.02)
    return dict(methods=results,reused_development_panel=True,promotion_authorized=False)

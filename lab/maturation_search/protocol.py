"""Two independent maturation arms after the corresponding prior lanes finish."""
from pathlib import Path
import math
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'run_data/maturation-search'
EXPERIMENT='MATURATION-SEARCH-004'
SCIENCE_LIMIT='04:35:00'
BASELINE_SOURCE='bc84f727f8409a9fd489daeb54d45f3889f4f1a26ddcd900af474b751cf11eab'


def assignment(index):
    if type(index) is not int or not 0<=index<2:raise ValueError('unregistered maturation arm')
    method,topology=(('MATURE',423),('MATURE',424))[index]
    return dict(index=index,method=method,topology_seed=topology,optimizer_seed=199682+topology,
                proposal_seed=200682+topology,seconds=14400)


def comparison(rows,controls):
    if len(rows)!=2:raise ValueError('incomplete maturation panel')
    if sorted(r['assignment']['index'] for r in rows)!=list(range(2)):raise ValueError('duplicate or missing arm')
    for row in rows:
        if row['assignment'] != assignment(row['assignment']['index']) or not math.isfinite(row['loss']):
            raise ValueError('invalid maturation result identity or loss')
    results={}
    for method in ('MATURE',):
        selected=[r for r in rows if r['assignment']['method']==method]
        effects=[r['loss']-controls[str(r['assignment']['topology_seed'])]['loss'] for r in selected]
        results[method]=dict(deltas=effects,mean_delta=sum(effects)/2,worst_harm=max(effects),
            supports_fresh_panel=sum(effects)/2<=-.01 and max(effects)<=.02)
    return dict(methods=results,reused_development_panel=True,promotion_authorized=False)

PREDECESSOR_SOURCE = '40f8e534af9596685ea46ce07f4a246806d1c3d11fceca3cb40809a54d37d808'
PREDECESSOR_JOBS = ('2906320', '2906325')
PREDECESSOR_LANES = ('lane-1', 'lane-3')

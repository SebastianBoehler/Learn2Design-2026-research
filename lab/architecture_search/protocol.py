"""Two policies by two reused topologies; exactly four complete scored arms."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
RUN=ROOT/'run_data/architecture-search'
EXPERIMENT='ARCHITECTURE-SEARCH-001'
SCIENCE_LIMIT='04:35:00'
BASELINE_SOURCE='bc84f727f8409a9fd489daeb54d45f3889f4f1a26ddcd900af474b751cf11eab'


def assignment(index):
    if type(index) is not int or not 0<=index<4:raise ValueError('unregistered architecture arm')
    method,topology=(('QN',423),('QN',424),('BASIN',424),('BASIN',423))[index]
    return dict(index=index,method=method,topology_seed=topology,optimizer_seed=199682+topology,
                proposal_seed=200682+topology,seconds=14400)


def comparison(rows,controls):
    if len(rows)!=4:raise ValueError('incomplete architecture panel')
    if sorted(r['assignment']['index'] for r in rows)!=list(range(4)):raise ValueError('duplicate or missing arm')
    results={}
    for method in ('QN','BASIN'):
        selected=[r for r in rows if r['assignment']['method']==method]
        effects=[r['loss']-controls[str(r['assignment']['topology_seed'])]['loss'] for r in selected]
        results[method]=dict(deltas=effects,mean_delta=sum(effects)/2,worst_harm=max(effects),
            supports_fresh_panel=sum(effects)/2<=-.01 and max(effects)<=.02)
    return dict(methods=results,reused_development_panel=True,promotion_authorized=False)

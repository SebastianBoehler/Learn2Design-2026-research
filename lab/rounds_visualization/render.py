"""Bundle a standalone, German replay of measured slice experiments."""
import hashlib
import json
from pathlib import Path

import numpy as np
from plotly.offline import get_plotlyjs

from lab.telemetry.replay import read_trajectory
from .pilot import OUT, donor


def render():
    surface=json.loads((OUT/'surface.json').read_text())
    rounds=[]
    base_hash=None
    for number in (1,2,3):
        run=json.loads((OUT/f'round{number}.json').read_text())
        replay=read_trajectory((OUT/f'round{number}.jsonl').read_bytes())
        if not replay['frames'] or replay['terminal']['status'] != 'complete':
            raise ValueError('cannot render an incomplete or empty teaching run')
        if run['frames'] != replay['frames'] or run['events'] != replay['events']:
            raise ValueError('derived replay differs from retained raw')
        current=run['identity']['base_hash']
        if base_hash is not None and current != base_hash:
            raise ValueError('rounds must share one physical slice')
        base_hash=current
        rows=[]
        for frame in run['frames']:
            z=np.asarray(frame['vectors'])
            bounds=np.asarray(run['identity']['base']['bounds'])
            physical=bounds[0]+(bounds[1]-bounds[0])/(1+np.exp(-z))
            rows.append(dict(seconds=frame['seconds'],candidate_ids=frame['candidate_ids'],
                xy=physical.tolist(),losses=frame['losses'],feasible=frame['feasible'],
                evaluation_ids=frame['evaluation_ids']))
        run.pop('frames')
        run['frames']=rows
        rounds.append(run)
    fixed,_=donor()
    data=dict(surface=surface,rounds=rounds,donor_xy=fixed[surface['indices']].tolist(),
        pilot=json.loads((OUT/'pilot.json').read_text()))
    here=Path(__file__).parent
    html=(here/'view.html').read_text().replace('__PLOTLY__',get_plotlyjs())
    html=html.replace('__DATA__',json.dumps(data,allow_nan=False,separators=(',',':')))
    html=html.replace('__TRACES__',(here/'plot_traces.js').read_text())
    html=html.replace('__VIEW__',(here/'view.js').read_text())
    (OUT/'index.html').write_text(html)
    files=['surface.json','pilot.json','round1.json','round2.json','round3.json',
           'round1.jsonl','round2.jsonl','round3.jsonl','index.html',
           'round2-screen64-failed.jsonl','round2-screen64-failure.json']
    manifest=dict(scope='local CPU teaching preview; frozen policies restricted to two coordinates',
        files={name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in files},
        visualization_source={path.name:hashlib.sha256(path.read_bytes()).hexdigest()
                              for path in sorted(here.iterdir()) if path.is_file()},
        claims=['measured grid and recorded evaluated search states',
                'no four-hour comparison or hidden-topology generalization'],
        cloud_resources_used=False)
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(OUT/'index.html')


if __name__=='__main__':
    render()

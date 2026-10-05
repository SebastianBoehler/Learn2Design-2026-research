"""Render the refined measured phase slice without borrowing unrelated paths."""
import hashlib
import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go

from .pilot import OUT


def render():
    path=OUT/'phase-detail.json'
    data=json.loads(path.read_text())
    records=[json.loads(line) for line in (OUT/'phase-detail.jsonl').read_text().splitlines()]
    if records[-1]['status']!='complete':
        raise ValueError('incomplete phase measurements')
    rows=[{k:r[k] for k in ('x','y','loss','feasible')} for r in records if r['kind']=='evaluated']
    if rows!=data['points'] or records[-1]['points']!=len(rows):
        raise ValueError('phase summary differs from raw')
    source=Path(__file__).with_name('phase_detail.py')
    if hashlib.sha256(source.read_bytes()).hexdigest()!=data['source_sha256']:
        raise ValueError('phase measurement source changed')
    bounds=np.asarray(data['bounds'])
    if any(not bounds[0,0]<=r['x']<=bounds[1,0] or
           not bounds[0,1]<=r['y']<=bounds[1,1] for r in rows):
        raise ValueError('phase measurement is outside physical bounds')
    nx,ny=map(len,data['axes'])
    height=np.asarray([r['loss'] for r in rows]).reshape(ny,nx)
    fig=go.Figure(go.Surface(x=data['axes'][0],y=data['axes'][1],z=height,
        colorscale='Viridis',reversescale=True,opacity=.9,
        colorbar=dict(title='Loss'),name='Interpolierter Phasenschnitt',
        hovertemplate='Phase A: %{x:.3f}°<br>Phase B: %{y:.3f}°<br>Loss: %{z:.6f}<extra></extra>'))
    for feasible,label,color,symbol in [(True,'Zulässiger Messpunkt','#111827','circle'),
                                        (False,'Unzulässiger Messpunkt','#dc2626','x')]:
        subset=[r for r in rows if r['feasible']==feasible]
        fig.add_trace(go.Scatter3d(x=[r['x'] for r in subset],y=[r['y'] for r in subset],
            z=[r['loss'] for r in subset],mode='markers',name=label,
            marker=dict(size=3,color=color,symbol=symbol),
            hovertemplate='Phase A: %{x:.3f}°<br>Phase B: %{y:.3f}°<br>Loss: %{z:.6f}<extra>'+label+'</extra>'))
    fig.update_layout(margin=dict(l=30,r=30,t=40,b=25),
        scene=dict(xaxis_title='Phaseneinstellung A [Grad]',yaxis_title='Phaseneinstellung B [Grad]',zaxis_title='Loss ↓',
                   camera=dict(eye=dict(x=1.65,y=1.65,z=1.4))),
        legend=dict(orientation='h',y=1.05))
    chart=fig.to_html(full_html=False,include_plotlyjs=True,div_id='phase-map',
        default_height='620px',config=dict(responsive=True,displaylogo=False))
    feasible_count=sum(r['feasible'] for r in rows)
    html=f'''<!doctype html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Gemessener Phasenausschnitt</title><style>
body{{font-family:system-ui,sans-serif;margin:24px auto;padding:0 24px;max-width:1250px;color:#1e293b;background:#f6f7f9}}
h1{{font-size:clamp(26px,3vw,40px);margin:12px 0}}p{{font-size:17px;line-height:1.6;max-width:1000px}}
.chart{{background:white;border:1px solid #dbe0e6;border-radius:10px;overflow:hidden}}a{{color:#0369a1}}
</style></head><body><a href="index.html">Zurück zu den drei Runden</a>
<h1>Zwei Phasen. Mehr Landschaftsstruktur.</h1>
<p>Hier verändern wir die Phaseneinstellung an zwei Spiegeln: A ist {data['pairs'][0][0]},
B ist {data['pairs'][1][0]}. Diese Einstellung bestimmt, wie die Lichtwellen bei der
Überlagerung zueinander liegen. Die Achsen zeigen die Einstellung in Grad;
die Höhe und die Farbe zeigen den berechneten Loss. Kleinere Werte sind besser.</p>
<div class="chart">{chart}</div>
<p><strong>{len(rows)} echte Messpunkte, davon {feasible_count} zulässig.</strong>
Die anderen 192 Einstellungen bleiben beim gleichen gespeicherten Donor.
Die lokale Messung benötigte {data['seconds']:.1f} Sekunden ohne die vorgeschaltete Kompilierung.
Die farbige Fläche interpoliert zwischen den Messpunkten; kleine Senken können fehlen.</p>
<p>Dieser Ausschnitt zeigt mehr Interferenzstruktur als die zwei Spiegelanteile.
Die beiden Phasen wiederholen sich nach 180 Grad. Wir zeigen pro Achse einen
solchen Abschnitt. Tiefe Bereiche an gegenüberliegenden Rändern können zur
gleichen periodischen Senke gehören. Mehrere sichtbare Senken beweisen keine
getrennten Täler der vollständigen Landschaft.</p>
<p>Die drei aufgezeichneten Algorithmen liefen auf dem anderen Ausschnitt mit
zwei Spiegelanteilen. Hier sind ausschließlich Flächenmessungen dargestellt.
Für Suchwege auf dieser Fläche müssen die Algorithmen auf diesen Phasen laufen.</p>
<p><a href="phase-detail.json">Messwerte</a> ·
<a href="phase-detail.jsonl">Rohmessungen</a> ·
<a href="phase-manifest.json">Datei-Identität</a></p></body></html>'''
    (OUT/'phase.html').write_text(html)
    files=['phase-detail.json','phase-detail.jsonl','phase-probe.json','phase.html',
           'phase-probe-outside-bounds.json','phase-probe-outside-bounds-receipt.json']
    manifest=dict(scope=data['scope'],
        files={name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in files},
        measurement_source_sha256=data['source_sha256'],
        rendering_source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (OUT/'phase-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(OUT/'phase.html')


if __name__=='__main__':
    render()

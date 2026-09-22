"""Export an offline measured-search explorer; no simulator calls or fitting loss."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from plotly.offline import get_plotlyjs
from .data import build, ROOT, PACKET


def render():
    out = ROOT / 'run_data/architecture-search/search-view-20260922'
    out.mkdir(exist_ok=True)
    data = build()
    payload = json.dumps(data, allow_nan=False, separators=(',',':'))
    (out/'data.json').write_text(payload)
    template = Path(__file__).with_name('view.html').read_text()
    result = template.replace('__VIEW_JS__', Path(__file__).with_name('view.js').read_text())
    result = result.replace('__PLOTLY__', get_plotlyjs()).replace('__DATA__', payload)
    (out/'index.html').write_text(result)
    metadata = dict(created_at=datetime.now(timezone.utc).isoformat(),
        verification_sha256=hashlib.sha256(PACKET.read_bytes()).hexdigest(),
        data_sha256=hashlib.sha256(payload.encode()).hexdigest(),
        html_sha256=hashlib.sha256(result.encode()).hexdigest(),
        note='All raw evaluation shards required and hash-verified. Local terrain interpolates feasible cell medians in PCA space, full-run retrospective context, not true loss geometry. Measured optimizer trails are request/slot matched, decimated and split at resets; QN shows gradient-evaluated accepted states. Playback restyles data without replacing the camera.',
        panels={k:dict(dimension=v['dimension'],variance=v['variance'],
            coverage=[dict(method=m['method'],retained=m['retained_shards'],total=m['total_shards'],cloud=len(m['cloud']),discoveries=len(m['path'])) for m in v['methods']]) for k,v in data.items()})
    (out/'manifest.json').write_text(json.dumps(metadata,indent=2)+'\n')
    print(out/'index.html')


if __name__ == '__main__':
    render()

"""Lead check: in-bounds mass ablation on all ten ST1 p3 Round 4 endpoints (stock x64, CPU)."""
import json, sys
from pathlib import Path
sys.path.insert(0, '.journal/2026-12-03-clean-cut-review/gpt')
import check_optomechanical_response as m

p3 = {r['case']: r for l in m.ST1.read_text().splitlines() if (r := json.loads(l))['label'] == 'p3'}
out = Path('.journal/2026-12-03-clean-cut-review/lead/mass-census.jsonl')
done = {json.loads(l)['case'] for l in out.read_text().splitlines()} if out.exists() else set()
for c in sorted(p3, key=lambda s: int(s[1:])):
    if c in done:
        continue
    a = m.measure(c + '-all', p3[c])  # suffix avoids the template branch
    with out.open('a') as f:
        f.write(json.dumps({'case': c, 'best': p3[c]['best'], 'analysis': a}) + '\n')

"""Plot full feasible incumbent histories for the two new flight cases."""
import hashlib
import json
import math
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'run_data/full-retention-20260924/flight-search/arms'
DEST = Path(__file__).resolve().parent
STYLE = {
    'N': ('Native Adam', '#343B45', '--'),
    'U': ('Fixed proposals', '#0072B2', '--'),
    'S': ('Submission 213', '#E69F00', '--'),
    'DE': ('DE', '#CC79A7', '-'),
    'COUPLING': ('COUPLING', '#D55E00', '-'),
    'JOINT': ('JOINT', '#009E73', '-'),
}
plt.rcParams.update({'font.size': 10, 'axes.spines.top': False,
                     'axes.spines.right': False, 'svg.fonttype': 'none'})
fig, axes = plt.subplots(2, 2, figsize=(12, 8))
inputs = {}

for col, seed in enumerate((425, 426)):
    arms = []
    for index in (range(6, 9) if seed == 425 else range(9, 12)):
        arms.append(index)
    for index in (range(12, 15) if seed == 425 else range(15, 18)):
        arms.append(index)
    identities = set()
    for index in arms:
        directory = DATA / str(index)
        result_path = directory / 'result.json'
        result = json.loads(result_path.read_text())
        stamp = json.loads((directory / 'validated.json').read_text())
        assert result['status'] == 'success' and result['assignment']['topology_seed'] == seed
        assert hashlib.sha256(result_path.read_bytes()).hexdigest() == stamp['result_sha256']
        identities.add(result['identity']['base_hash'])
        curve_path = directory / 'curve.json'
        assert hashlib.sha256(curve_path.read_bytes()).hexdigest() == result['files']['curve.json']
        inputs[str(curve_path.relative_to(ROOT))] = result['files']['curve.json']
        best = math.inf
        points = []
        for event in json.loads(curve_path.read_text()):
            seconds = event['seconds']
            assert 0 <= seconds <= 14430
            for loss, feasible in zip(event['losses'], event['feasible'], strict=True):
                if feasible and loss is not None and seconds <= 14400 and loss < best:
                    best = loss
                    points.append((seconds / 60, best))
        assert points and best == result['loss']
        points.append((240, best))
        method = result['method']
        label, color, line = STYLE[method]
        for ax in axes[:, col]:
            ax.step(*zip(*points), where='post', label=f'{label}  {best:.4f}',
                    color=color, linestyle=line, linewidth=2)
            ax.scatter([240], [best], color=color, s=20, zorder=5)
    assert len(identities) == 1
    axes[0, col].set_title(f'Topology {seed} · six complete four-hour runs', weight='bold')
    axes[0, col].set_ylim(-.06, 1.6)
    axes[0, col].text(.02, .95, 'Early losses above 1.6 cropped',
                      transform=axes[0, col].transAxes, va='top', fontsize=8,
                      color='#666666')
    axes[0, col].legend(loc='upper right', frameon=False, fontsize=9)
    axes[1, col].set_title('Same curves · detailed loss range', weight='bold')
    axes[1, col].set_ylim(-.06, .65)
    for ax in axes[:, col]:
        ax.set(xlim=(0, 244), xlabel='Scored time (minutes)')
        ax.set_xticks([0, 60, 120, 180, 240])
        ax.grid(axis='y', alpha=.18)
for ax in axes[:, 0]:
    ax.set_ylabel('Best physically feasible loss · lower is better')
fig.suptitle('Flight search · new topology comparison', y=.985,
             fontsize=15, weight='bold')
fig.text(.5, .03, 'Exact Objective curves · one optimizer seed per topology · '
         'local SHA checks; mechanism replay passed on cluster',
         ha='center', fontsize=9)
fig.subplots_adjust(top=.91, bottom=.10, hspace=.34, wspace=.2)
name = '2026-09-24-flight-fresh'
for ext in ('png', 'svg', 'pdf'):
    fig.savefig(DEST / f'{name}.{ext}', dpi=200, facecolor='white',
                bbox_inches='tight')
plt.close(fig)
(DEST / f'{name}.provenance.json').write_text(json.dumps({
    'inputs': inputs,
    'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'transform': 'Post-step best feasible Objective loss, exact scored time; '
                 'terminal plateaus extended to 240 minutes; vertical cropping labeled.',
    'limits': 'Two new cases, one optimizer seed each, A100 development runtime; '
              'no hidden-topology rank estimate or H100 transfer test.',
}, indent=2) + '\n')

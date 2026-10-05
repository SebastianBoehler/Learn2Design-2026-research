"""Plot retained, incomplete second-seed traces without extrapolation."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from zoneinfo import ZoneInfo
from datetime import datetime

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from lab.experiment_scoring import endpoint


def curve(trace):
    best, previous = math.inf, -1.0
    seconds, losses = [], []
    for row in trace:
        time = row['seconds']
        if not math.isfinite(time) or time < previous or time < 0:
            raise ValueError('invalid Objective time order')
        previous = time
        if time > 14400:
            continue
        if len(row['losses']) != len(row['feasible']):
            raise ValueError('loss/feasibility batch differs')
        for loss, feasible in zip(row['losses'], row['feasible'], strict=True):
            if feasible is True and loss is not None:
                value = float(loss)
                if math.isfinite(value):
                    best = min(best, value)
        if math.isfinite(best):
            seconds.append(time)
            losses.append(best)
    if not losses:
        raise ValueError('no finite feasible observation')
    assert losses[-1] == endpoint(trace, budget_seconds=min(max(previous, 1), 14400))['score']
    return seconds, losses


def build(snapshot, output):
    snapshot, output = Path(snapshot), Path(output)
    hashes = json.loads((snapshot / 'hash-receipt.json').read_text())
    observed = datetime.strptime(snapshot.name, '%Y%m%dT%H%M%SZ').replace(
        tzinfo=ZoneInfo('UTC')).astimezone(ZoneInfo('Europe/Berlin'))
    source = '4f9cb34cdaa036a717e2e96bf37accbe3f8acdac8e3a702348138d21b9a5dd38'
    rows, summary = {}, {}
    for case in ('F1', 'F3'):
        for method in ('N', 'R'):
            arm = f'{case}repeat-{method}'
            prefix = snapshot / 'results' / arm
            for name in ('trace.json', 'runtime.json', 'scored-start.json', 'result.json'):
                path = prefix / name
                key = f'results/{arm}/{name}'
                if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[key]:
                    raise ValueError('snapshot hash differs: ' + key)
            marker = json.loads((prefix / 'scored-start.json').read_text())
            result = json.loads((prefix / 'result.json').read_text())
            if marker['source_sha256'] != source or result['source_sha256'] != source:
                raise ValueError('repeat source differs')
            if marker['entry_eval_count'] != 0 or marker['assignment'] != result['assignment']:
                raise ValueError('repeat start differs')
            trace = json.loads((prefix / 'trace.json').read_text())['trace']
            seconds, losses = curve(trace)
            rows[arm] = (seconds, losses)
            summary[arm] = dict(best_feasible_loss=losses[-1],
                retained_scored_minutes=seconds[-1] / 60, optimizer_seed=marker['assignment']['optimizer_seed'],
                scored_start=marker['at'], source_sha256=source,
                trace_sha256=hashes[f'results/{arm}/trace.json'], complete_endpoint=False)
    # Compare at the latest retained horizon common to each N/R pair.
    comparisons = {}
    for case in ('F1', 'F3'):
        cutoff = min(rows[f'{case}repeat-{m}'][0][-1] for m in ('N', 'R'))
        scores = {}
        for method in ('N', 'R'):
            t, y = rows[f'{case}repeat-{method}']
            scores[method] = next(loss for time, loss in reversed(list(zip(t, y))) if time <= cutoff)
        comparisons[case] = dict(common_minutes=cutoff / 60, scores=scores,
                                 N_minus_R=scores['N'] - scores['R'])
    plt.rcParams.update({'font.size': 11, 'axes.spines.top': False,
                         'axes.spines.right': False})
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), constrained_layout=True)
    colors = {'N': '#0072B2', 'R': '#D55E00'}
    xmax = max(t[-1] for t, _ in rows.values()) / 60
    for case, ax in zip(('F1', 'F3'), axes, strict=True):
        for method in ('N', 'R'):
            t, y = rows[f'{case}repeat-{method}']
            x = [v / 60 for v in t]
            ax.step(x, y, where='post', color=colors[method],
                    linestyle='-' if method == 'N' else '--', linewidth=2,
                    label=f'{method}: {y[-1]:.4f} at {x[-1]:.1f} min')
            ax.scatter([x[-1]], [y[-1]], color=colors[method], s=25, zorder=4)
        ax.set(title=f'{case} · optimizer seed {summary[f"{case}repeat-N"]["optimizer_seed"]}',
               xlabel='Scored minutes (240-minute run)', ylabel='Best feasible logged loss · lower is better',
               xlim=(0, xmax * 1.06))
        ax.set_yscale('symlog', linthresh=0.5)
        ax.grid(alpha=0.2)
        ax.legend(fontsize=9)
        ax.axvline(comparisons[case]['common_minutes'], color='#777777',
                   linewidth=0.8, alpha=0.5)
    fig.suptitle(f'Second-seed repeats · retained at {observed:%H:%M} Berlin\n'
                 'Incomplete prefixes; curves stop at the last retained observation', fontsize=14)
    output.mkdir(parents=True, exist_ok=True)
    for extension in ('png', 'svg', 'pdf'):
        fig.savefig(output / f'loss-so-far.{extension}', dpi=170)
    plt.close(fig)
    receipt = dict(observed_at=observed.isoformat(), snapshot=str(snapshot.resolve()),
                   arms=summary, equal_time_comparisons=comparisons,
                   score='Minimum Objective-logged loss with physical feasibility true; no extrapolation.')
    (output / 'progress.json').write_text(json.dumps(receipt, indent=2) + '\n')
    return receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(build(args.snapshot, args.output), indent=2))

"""Predeclare one selected replication and two unfiltered topology draws."""
import json
from pathlib import Path
import random

from lab.experiment_context import prepare

ROOT = Path(__file__).resolve().parents[2]
DRAW_SEED = 202610020951


def build():
    original = json.loads((ROOT / 'run_data/final-four-20261001/frozen-v2/plan.json').read_text())
    j2 = next(row for row in original['panel'] if row['case'] == 'J2')
    draw = random.Random(DRAW_SEED)
    rows = [('J2', j2['topology_seed'], 301003, 'selected_J2_second_optimizer_seed')]
    rows += [(f'K{i}', draw.randrange(1, 2**31), 302000+i, 'outcome_blind_draw')
             for i in (2, 3)]
    contexts = []
    for case, topology, optimizer, cohort in rows:
        objective, context = prepare(topology, optimizer, 14400)
        contexts.append(dict(context, case=case, cohort=cohort, entry_eval_count=objective.eval_count))
    if contexts[0]['base_hash'] != j2['base_hash']:
        raise ValueError('retained J2 base identity changed')
    return dict(selection_seed=DRAW_SEED, cases=contexts,
                selection='J2 selected after results; two consecutive unfiltered topology draws; zero evaluations')

"""Four H arms matched to retained complete S controls."""
from pathlib import Path

from lab.fresh_panel.protocol import assignment as original_assignment

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).parent
RUN = ROOT / 'run_data/fresh-panel-h'
EXPERIMENT = 'FRESH-PANEL-H-001'
INDICES = (1, 3, 5, 7)


def assignment(index):
    if index not in INDICES:
        raise ValueError('unregistered H follow-up arm')
    case = original_assignment(index)
    if case['method'] != 'H' or case['seconds'] != 14_400:
        raise ValueError('H follow-up assignment differs')
    return case

"""Separately frozen technical repair: QN423 followed by QN424 only."""
from pathlib import Path
from lab.architecture_search.protocol import BASELINE_SOURCE, SCIENCE_LIMIT
from lab.architecture_search.protocol import assignment as original_assignment

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/'run_data/architecture-repair'
EXPERIMENT = 'ARCHITECTURE-SEARCH-001R-QN'
ORIGINAL_SOURCE = 'c4d324090655b064c9ffc02b3235887fa17db094dbbb526a7fa1233075b5af23'
ORIGINAL_JOBS = {'lane-0': '2905012', 'smoke-1': '2905013', 'lane-1': '2905014'}
ESTIMATED_GPU_HOURS = 2 * (4 + 35 / 60) + 2 * 5 / 60


def assignment(index):
    if type(index) is not int or index not in (0, 1):
        raise ValueError('repair authorizes only two QN arms')
    return original_assignment(index)

"""Prepared BASIN423 replacement; launch requires prior pending-job cancellation."""
from pathlib import Path
from lab.architecture_search.protocol import BASELINE_SOURCE, SCIENCE_LIMIT
from lab.architecture_search.protocol import assignment as original_assignment

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT/'run_data/architecture-basin-repair'
EXPERIMENT = 'ARCHITECTURE-SEARCH-001R-BASIN'
ORIGINAL_SOURCE = 'c4d324090655b064c9ffc02b3235887fa17db094dbbb526a7fa1233075b5af23'
ORIGINAL_JOBS = {'lane-2': '2905016', 'smoke-3': '2905017', 'lane-3': '2905018'}
ESTIMATED_GPU_HOURS = 4 + 40/60


def assignment(index):
    if type(index) is not int or index != 3:
        raise ValueError('repair authorizes only the existing BASIN423 case')
    return original_assignment(index)

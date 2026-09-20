"""EXP116R: exact submission213, with backend-scoped diagnostic sample identities."""
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RUN_DIR = ROOT/'run_data/exp116r'
PREFIX = 'exp116r-public-panel-'
ZIP_SHA = 'b2b3baf3e7acf3d6f87e3bcfd4138cd0b0526bfdfb47dc63d581039f202ff35c'
ZIP_PATH = ROOT/'run_data/exp112/draft-package-87cacf80.zip'
NOMINAL_SECONDS, STOP_SECONDS = 14400, 3600
CHECKPOINTS = (900, 1800, 3600)
DEADLINE = '2026-09-11T19:00:00+02:00'
LATEST_START = '2026-09-11T11:30:00+02:00'
PACKAGES = ('jax[cuda13]==0.9.0.1', 'dfbench[cuda13]==0.3.3',
            'differometor==0.0.5', 'optax==0.2.8', 'numpy==2.4.6', 'h5py==3.16.0')
PAIRS = ((419164888,771850990), (910574073,424237334),
         (891065062,929044270), (720200356,174477668),
         (654200764,541268051), (1038908541,1844528431),
         (402803193,1082025484), (842892044,1072187562),
         (136269361,267997051), (2139912011,1732111275))
LANES = {'a': (1,2,3,5,7,9), 'b': (1,2,4,6,8,10)}


def assignment(lane, index):
    if lane not in LANES or type(index) is not int or not 0 <= index < 6:
        raise ValueError('unregistered public panel lane/block')
    run = LANES[lane][index]
    topology, optimizer = PAIRS[run-1]
    return dict(official_run=run, topology_seed=topology, optimizer_seed=optimizer)


def admission(index, now=None):
    assignment('a', index)
    now = now or datetime.now(timezone.utc)
    if now.utcoffset() is None:
        raise ValueError('public panel admission requires timezone')
    remaining = (6-index)*(STOP_SECONDS+600)
    if (datetime.fromisoformat(DEADLINE)-now).total_seconds() < remaining:
        raise RuntimeError('complete remaining public panel cannot meet deadline')
    if index == 0 and now > datetime.fromisoformat(LATEST_START):
        raise RuntimeError('public panel initial admission expired')

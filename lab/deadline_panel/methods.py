"""Path-aware factories for the submitted/native and EXP121 policies."""
import hashlib
from pathlib import Path

from lab.probe_allocation.variants import load


ASSETS = {
    'rank4_compatible.py': '54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3',
    'dataset.h5': '149f6aac17aff2e33750b4e1b6cebd3cef1c39d47ae49a3a7ed77315cb7838a7',
    'canonical_index.npz': '4cb9e632f068879e7394d4cc8299835bd6b46b7753f82626f83977c91484fc24',
}
ROOT = Path(__file__).resolve().parents[2]
HELPERS = (
    'lab/__init__.py', 'lab/deadline_panel/__init__.py',
    'lab/deadline_panel/methods.py', 'lab/deadline_panel/recording.py',
    'lab/deadline_panel/worker.py', 'lab/probe_allocation/__init__.py',
    'lab/deadline_panel/selection.py', 'lab/deadline_panel/preparation.py',
    'lab/deadline_panel/allocation.py',
    'lab/probe_allocation/variants.py',
    'lab/reset_age/algorithm.py', 'lab/reset_age/patch.py',
    'lab/reset_age/mixed.py', 'lab/reset_age/state.py',
    'lab/public_reference/screen_audit.py',
    'lab/public_reference/phases.py', 'lab/campaigns/__init__.py',
    'lab/campaigns/durable_json.py',
)


def assets(package):
    """Bind these policies to the assets in submitted ZIP 213, before evaluation."""
    directory = Path(package).resolve(strict=True) / 'assets'
    for name, expected in ASSETS.items():
        with (directory / name).open('rb') as stream:
            actual = hashlib.file_digest(stream, 'sha256').hexdigest()
        if actual != expected:
            raise ValueError(f'submitted asset differs: {name}')
    return directory


def build(*, package, method):
    """S: mixed clocks; N: native clocks; R/C/U: exact EXP121 initial refinement."""
    if method not in ('S', 'N', 'R', 'C', 'U'):
        raise ValueError('method must be S, N, R, C or U')
    return load(assets(package) / 'rank4_compatible.py', method)


def source_files(package):
    """Explicit local dependency closure; runtime pip packages are separate."""
    directory = assets(package)
    package = directory.parent
    attribution = ('ATTRIBUTION.md', 'REFERENCE_LICENSE.txt', 'REFERENCE_PROVENANCE.json',
                   'requirements.txt')
    return ([directory / name for name in ASSETS]
            + [package / name for name in attribution]
            + [ROOT / name for name in HELPERS])

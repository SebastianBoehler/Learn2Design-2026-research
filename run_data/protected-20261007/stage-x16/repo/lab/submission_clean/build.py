"""Build one regular `submission.py` from the frozen N366 package.

N366 loads `assets/rank4_compatible.py` through `exec(compile(...))` after five text
patches (lab/reset_age/patch.py, corrected=False) and wraps it twice. The organizers
repaired that by hand in Rounds 2 and 3 and asked for a direct module that uses
only the documented Objective. This build writes the same patched source as plain
code with these anchored, counted edits and nothing else:

1. the five reset-age patches applied once at build time (no runtime exec);
2. `CorrectionAge` inlined instead of imported from `lab.reset_age.state`;
3. `_optimization_pairs` shim attributes renamed to the documented
   `optimization_pairs` (values were already `obj.optimization_pairs`);
4. the per-donor `UIFOProblem` fallback removed: every size-3 donor topology is in
   the bundled key index (11678/11678), so it was unreachable for size-3 problems;
5. assets resolved from `<archive>/assets`;
6. the FreshAlgorithm/MyAlgorithm wrapper semantics (fresh state per call, no
   overrides or resume, fail-closed phase check) moved into the single
   `OptimizationAlgorithm` subclass as its `optimize()`;
7. organizer-managed requirements (jax, dfbench, differometor) dropped: the
   evaluator ignores those declarations.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

from .variants import _ma_edits, _pt_edits, _replace, _sh_edits

HEADER = '''"""Learn2Design 2026 submission (team s_boehler): N366 as one regular module.

Public-dataset donor initialization, diverse screening and native-clock parallel
Adam, derived from the public rank-4 ParallelAdam recipe. Only the documented
Objective interface is used; no simulator import, no private attributes, no
runtime code generation. Assets (Differometor-30k subset and its key index) live
in ./assets.
"""
from __future__ import annotations

import jax as _jax_for_x64

_jax_for_x64.config.update("jax_enable_x64", True)  # N366 enabled x64 before loading the recipe

'''

CORRECTION_AGE = '''

class CorrectionAge:
    """Per-slot Adam bias-correction clock (corrected=False: global step) plus bounded
    observations of updates after selection/kick events (bookkeeping only)."""

    def __init__(self, slots, corrected):
        self.ages = np.zeros(slots, dtype=np.int64)
        self.corrected = corrected
        self.global_step = 0
        self.events = []
        self.samples = []
        self.observation_seconds = 0.0
        self.bookkeeping_seconds = 0.0

    def advance(self, step):
        started = time.perf_counter()
        if step != self.global_step + 1:
            raise ValueError("nonsequential or resumed correction clock")
        self.global_step = step
        self.ages += 1
        result = self.ages[:, None] if self.corrected else step
        self.bookkeeping_seconds += time.perf_counter() - started
        return result

    def clear(self, kind, indices, step, progress):
        started = time.perf_counter()
        indices = np.asarray(indices, dtype=np.int64)
        if step != self.global_step or len(set(indices.tolist())) != len(indices):
            raise ValueError("invalid moment-clear event")
        if np.any(indices < 0) or np.any(indices >= len(self.ages)):
            raise ValueError("moment-clear slot out of range")
        self.events.append(dict(kind=kind, step=int(step), progress=float(progress),
                                slots=indices.tolist(), ages_before=self.ages[indices].tolist()))
        self.ages[indices] = 0
        self.bookkeeping_seconds += time.perf_counter() - started

    def observe(self, update, gradient, losses, feasible, progress, seconds):
        if not any(0 < self.global_step - e["step"] <= 100 for e in self.events):
            return
        started = time.perf_counter()
        u, g = np.asarray(update), np.asarray(gradient)
        self.samples.append(dict(step=self.global_step, ages=self.ages.tolist(),
            progress=float(progress), seconds=float(seconds),
            update_norm=np.linalg.norm(u, axis=1).tolist(),
            gradient_norm=np.linalg.norm(g, axis=1).tolist(),
            finite_update=np.isfinite(u).all(axis=1).tolist(),
            losses=[float(x) if np.isfinite(x) else None for x in losses],
            feasible=np.asarray(feasible, dtype=bool).tolist()))
        self.observation_seconds += time.perf_counter() - started
'''

WRAPPER = '''

def _mechanism_failures(phases):
    # The native screen warmup retries batch 8 before start_logging; every other
    # declared phase failure is fail-closed (as in N366's submission wrapper).
    return [s for s in phases if "failed" in s.lower()
            and not s.startswith("screen warm failed, fallback ")]


'''

OPTIMIZE = '''    def optimize(self, objective, init_params=None, random_seed=None, **kwargs):
        """N366 semantics: fresh optimizer state on every call, no overrides or resume,
        and a fail-closed check of the declared optimizer phases."""
        if kwargs:
            raise ValueError("unregistered optimizer overrides or resume")
        if self.__dict__.get("_n366_used"):
            self.__dict__.clear()
            self.__init__()
        self._n366_used = True
        if self._resume_from:
            raise ValueError("resume is not part of the submitted policy")
        result = self._optimize_once(objective, init_params=init_params, random_seed=random_seed)
        failures = _mechanism_failures(self.phase_log)
        if failures:
            raise RuntimeError("Declared optimizer phases failed: " + "; ".join(failures))
        return result

'''

DONOR_FALLBACK = '''        if keys is None:
            from dfbench.problems import UIFOProblem  # lazy
            donor_prob = UIFOProblem(size=self._topo_size.get(topology, 3), topology=topology)
            keys = problem_pair_keys(donor_prob)
'''
DONOR_FIX = '''        if keys is None:  # every size-3 donor is in the bundled key index
            raise KeyError(f"donor topology {topology} missing from canonical_index.npz")
'''


def build_source(original: str, variant: str = 'N') -> str:
    from lab.reset_age.patch import source_text
    text = source_text(original, False)  # the five N366 patches, applied once
    text = _replace(text, 'from __future__ import annotations\n', '')  # hoisted into HEADER
    text = _replace(text, '        from lab.reset_age.state import CorrectionAge\n', '')
    text = _replace(text, '_HERE = Path(__file__).resolve().parent\n',
                    '_HERE = Path(__file__).resolve().parent / "assets"\n')
    text = _replace(text, '_optimization_pairs', 'optimization_pairs', count=5)
    text = _replace(text, DONOR_FALLBACK, DONOR_FIX)
    text = _replace(text, '    def optimize(self, objective: Objective, init_params=None, random_seed=None, **kw):',
                    OPTIMIZE + '    def _optimize_once(self, objective: Objective, init_params=None, random_seed=None, **kw):')
    for banned in ('exec(', 'compile(', 'differometor', 'UIFOProblem(', 'import UIFOProblem', '_optimization_pairs', 'lab.'):
        if banned in text:
            raise ValueError(f'clean source still contains {banned!r}')
    if variant in ('SH', 'SH2'):
        text = _sh_edits(text, corpus=variant == 'SH2')
    elif variant in ('PT', 'PTC', 'PTC2'):
        text = _pt_edits(text, corpus=variant in ('PTC', 'PTC2'), big=variant == 'PTC2')
    elif variant == 'MA':
        text = _ma_edits(text)
    elif variant == 'MAL':
        from lab.structgen.variants import mal_edits
        text = mal_edits(_ma_edits(text))
    elif variant == 'MAL3':
        from lab.structgen.variants import mal3_edits
        text = mal3_edits(_ma_edits(text))
    elif variant == 'MAL4':
        from lab.structgen.variants import mal4_edits
        text = mal4_edits(_ma_edits(text))
    elif variant == 'MAL5':
        from lab.structgen.adaptive import mal5_edits
        text = mal5_edits(_ma_edits(text))
    elif variant == 'MAL5X':
        from lab.structgen.adaptive import mal5x_edits
        text = mal5x_edits(_ma_edits(text))
    elif variant == 'MALM':
        from lab.structgen.variants import lm_edits, mal_edits
        text = lm_edits(mal_edits(_ma_edits(text)))
    elif variant != 'N':
        raise ValueError(f'unknown variant {variant!r}')
    return HEADER + text + CORRECTION_AGE + WRAPPER


MEMBERS = ('submission.py', 'requirements.txt', 'assets/dataset.h5', 'assets/canonical_index.npz')


LIBRARY = 'assets/endpoint_library.json'
LIBRARY_VARIANTS = ('MAL', 'MALM', 'MAL3', 'MAL4', 'MAL5', 'MAL5X')


def build(n366_dir: Path, out_dir: Path, variant: str = 'N', library: Path | None = None) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'assets').mkdir(exist_ok=True)
    original = (n366_dir / 'assets/rank4_compatible.py').read_text()
    (out_dir / 'submission.py').write_text(build_source(original, variant))
    managed = ('jax', 'dfbench', 'differometor')  # organizer-managed; the validator ignores them
    lines = [ln for ln in (n366_dir / 'requirements.txt').read_text().splitlines()
             if ln.strip() and not ln.split('[')[0].split('=')[0].strip().lower() in managed]
    (out_dir / 'requirements.txt').write_text('\n'.join(lines) + '\n')
    for name in ('dataset.h5', 'canonical_index.npz'):
        (out_dir / 'assets' / name).write_bytes((n366_dir / 'assets' / name).read_bytes())
    members = MEMBERS
    if variant in LIBRARY_VARIANTS:
        if library is None:
            raise ValueError(f'variant {variant} needs --library')
        (out_dir / LIBRARY).write_bytes(library.read_bytes())
        members = MEMBERS + (LIBRARY,)
    zip_path = out_dir.with_suffix('.zip')
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for member in members:
            info = zipfile.ZipInfo(member, date_time=(2026, 10, 7, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, (out_dir / member).read_bytes())
    sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
    manifest = dict(variant=variant, source_n366_rank4_sha256=sha(n366_dir / 'assets/rank4_compatible.py'),
                    members={m: sha(out_dir / m) for m in members}, zip=str(zip_path), zip_sha256=sha(zip_path))
    (out_dir.parent / f'build-manifest{"" if variant == "N" else "-" + variant}.json').write_text(json.dumps(manifest, indent=1))
    return manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--n366', type=Path, required=True, help='extracted N366 archive')
    parser.add_argument('--out', type=Path, required=True, help='package directory (zip written beside it)')
    parser.add_argument('--variant', choices=('N', 'SH', 'SH2', 'PT', 'PTC', 'PTC2', 'MA', 'MAL', 'MALM', 'MAL3', 'MAL4', 'MAL5', 'MAL5X'), default='N')
    parser.add_argument('--library', type=Path, help='endpoint library JSON (lab.structgen.library) for MAL')
    args = parser.parse_args()
    print(json.dumps(build(args.n366, args.out, args.variant, args.library), indent=1))


if __name__ == '__main__':
    main()

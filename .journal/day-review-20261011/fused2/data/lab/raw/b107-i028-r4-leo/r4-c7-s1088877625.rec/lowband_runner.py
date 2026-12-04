#!/usr/bin/env python3
"""R2 low-band race (runner kind): BASE (steered-r14) whose low-fidelity race runs on a low-band frequency grid.

Atlas (docs/research/2026-11-29-landscape-atlas.md): 20-108 Hz holds ~0.47 of the within-topology endpoint variance
and ~0.49 of the deepest-basin gap; basin identity explains ~0.90 of the low-band variance. BASE races 1024 starts on a
10-frequency grid spread evenly (log) over 20-5000 Hz, so ~3 of its 10 points sit in the band that separates basins.
This wrapper changes only that grid; everything else (random 1024 cap, 50-step rungs to 128, extra low-fi steps,
full-fidelity re-rank to 64 on the official 50-point grid, descent, hand-over, S2fTX) is BASE, call for call.

  --lb-grid 6   pure low band: 6 points log-spaced 20-108 Hz (race ranks by low-band loss only)
  --lb-grid 9   low-band weighted: 5 points 20-108 Hz + 180, 450, 1150, 3000 Hz
  --lb-grid 10  BASE's own grid (no override; control for --lb-noextra)
  --lb-rung N   race rungs of N low-fi steps instead of BASE's 50 (R8 fastrung: earlier switch)
  --lb-noextra  skip BASE's extra low-fi steps on the 128 survivors: switch to full fidelity as soon as the halving
                reaches 128 (R2 lb6 lost depth to within-basin polish, plausibly from those steps drifting the rows
                toward the race grid's band)

Mechanism: the race's survivor cuts decide the hand-over basin; ranking by the band that carries basin identity
should keep starts in deeper basins. The low-fi value is never scored (full-fidelity values only).
How: dfbench's OpticalSetupProblem sets `_frequencies` in __init__ and UIFOProblem computes its Voyager target on that
grid right after, so overriding the grid for one sentinel n_frequencies gives a consistent coarse objective; the HX1
Context accepts the sentinel as a low-fi size. The official 50-point objective is untouched (n_frequencies 50).

    python lowband_runner.py --lb-grid 6 <CT1/S2fTX flags>     (LAB_SRC = deployed src/ root)
"""
import base64
import hashlib
import inspect
import os
import sys
from pathlib import Path

import numpy as np

GRIDS = {6: np.logspace(np.log10(20.0), np.log10(108.0), 6),
         9: np.concatenate([np.logspace(np.log10(20.0), np.log10(108.0), 5), [180.0, 450.0, 1150.0, 3000.0]]),
         10: None}  # BASE's grid
EXTRA = "        while ctx.elapsed() < t_switch - 15 and pool.shape[0] >= 64:\n"
BASE_SHA = "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f"
# steered-r14.py (BASE racing module, i000), embedded because runner-kind jobs upload only this script
BASE_CODE = base64.b64decode('aW1wb3J0IG51bXB5IGFzIG5wCgpkZWYgc2VhcmNoKGN0eCk6CiAgICBsYiA9IG5wLmFzYXJyYXkoY3R4LmxiLCBmbG9hdCk7IHViID0gbnAuYXNhcnJheShjdHgudWIsIGZsb2F0KQogICAgc3BhbiA9IHViIC0gbGIKICAgIHRtID0gbnAuYXNhcnJheShjdHgudHVuaW5nX21hc2ssIGJvb2wpCiAgICBYID0gbnAuYXNhcnJheShjdHgudHJhbnNwbGFudF9hbGwoKSwgZmxvYXQpCiAgICBYID0gbnAuY2xpcChYLCBsYiArIDFlLTYgKiBzcGFuLCB1YiAtIDFlLTYgKiBzcGFuKQogICAgWiA9IG5wLmNsaXAobnAuYXNhcnJheShjdHgudG9feihYKSwgZmxvYXQpLCAtMTQsIDE0KQogICAgWiA9IG5wLm5hbl90b19udW0oWikKICAgICMgb3JkZXIgYnkgZG9ub3IgbG9zcyBpcyB1bmtub3duIGhlcmU7IGtlZXAgYWxsLCBjYXAgYXQgMTAyNCBieSByYW5kb20gc3Vic2V0CiAgICBuID0gWi5zaGFwZVswXQogICAgaWYgbiA+IDEwMjQ6CiAgICAgICAgaWR4ID0gY3R4LnJuZy5jaG9pY2UobiwgMTAyNCwgcmVwbGFjZT1GYWxzZSkKICAgICAgICBaID0gWltpZHhdCiAgICBkZWYgcGFkKEEpOgogICAgICAgIHIgPSAoLUEuc2hhcGVbMF0pICUgNjQKICAgICAgICBpZiByOgogICAgICAgICAgICBBID0gbnAuY29uY2F0ZW5hdGUoW0EsIEFbY3R4LnJuZy5pbnRlZ2VycygwLCBBLnNoYXBlWzBdLCByKV1dLCAwKQogICAgICAgIHJldHVybiBBCiAgICBaID0gcGFkKFopCgogICAgZGVmIGV2KHosIGZpZCk6CiAgICAgICAgaWYgZmlkID49IDUwOgogICAgICAgICAgICBmLCBnID0gY3R4LmV2YWxfeih6KQogICAgICAgIGVsc2U6CiAgICAgICAgICAgIGYsIGcgPSBjdHguZXZhbF96X2xvd2ZpKHosIGZpZCkKICAgICAgICBmID0gbnAubmFuX3RvX251bShucC5hc2FycmF5KGYsIGZsb2F0KSwgbmFuPTFlMywgcG9zaW5mPTFlMywgbmVnaW5mPTFlMykKICAgICAgICBnID0gbnAubmFuX3RvX251bShucC5hc2FycmF5KGcsIGZsb2F0KSkKICAgICAgICByZXR1cm4gZiwgZwoKICAgIGRlZiByYWNlKHosIHN0ZXBzLCBmaWQsIGZyZWV6ZSwgbHIsIG09Tm9uZSwgdj1Ob25lKToKICAgICAgICBpZiBtIGlzIE5vbmU6CiAgICAgICAgICAgIG0gPSBucC56ZXJvc19saWtlKHopOyB2ID0gbnAuemVyb3NfbGlrZSh6KQogICAgICAgIGJlc3QgPSBucC5mdWxsKHouc2hhcGVbMF0sIG5wLmluZikKICAgICAgICBieiA9IHouY29weSgpCiAgICAgICAgZm9yIHMgaW4gcmFuZ2UoMSwgc3RlcHMgKyAxKToKICAgICAgICAgICAgZiwgZyA9IGV2KHosIGZpZCkKICAgICAgICAgICAgaW1wID0gZiA8IGJlc3QKICAgICAgICAgICAgYmVzdCA9IG5wLndoZXJlKGltcCwgZiwgYmVzdCkKICAgICAgICAgICAgYnpbaW1wXSA9IHpbaW1wXQogICAgICAgICAgICBpZiBmcmVlemU6CiAgICAgICAgICAgICAgICBnID0gZy5jb3B5KCk7IGdbOiwgdG1dID0gMC4wCiAgICAgICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgICAgICBzdGVwID0gbHIgKiBkCiAgICAgICAgICAgIGlmIG5vdCBmcmVlemU6CiAgICAgICAgICAgICAgICBzdGVwID0gc3RlcC5jb3B5KCk7IHN0ZXBbOiwgdG1dICo9IDAuMwogICAgICAgICAgICB6ID0gbnAuY2xpcCh6IC0gc3RlcCwgLTE0LCAxNCkKICAgICAgICAgICAgaWYgY3R4LnJlbWFpbmluZygpIDwgMjoKICAgICAgICAgICAgICAgIGJyZWFrCiAgICAgICAgcmV0dXJuIHosIGJlc3QsIGJ6LCBtLCB2CgogICAgZGVmIHRvcCh6LCBzY29yZSwgayk6CiAgICAgICAgbyA9IG5wLmFyZ3NvcnQoc2NvcmUpWzprXQogICAgICAgIHJldHVybiBvCgogICAgdXNlX2xvdyA9IGN0eC5yZW1haW5pbmcoKSA+IDMzMAogICAgRklEID0gMTAKICAgIGlmIHVzZV9sb3c6CiAgICAgICAgdDAgPSBjdHguZWxhcHNlZCgpCiAgICAgICAgIyBmaXJzdCBjYWxsIGJ1aWxkcyB0aGUgbG93LWZpZGVsaXR5IGVuZ2luZQogICAgICAgIGV2KFpbOjY0XSwgRklEKQogICAgICAgIHRfc3dpdGNoID0gY3R4LmVsYXBzZWQoKSArIDAuNSAqIGN0eC5yZW1haW5pbmcoKQogICAgICAgIHBvb2wgPSBaCiAgICAgICAgd2hpbGUgcG9vbC5zaGFwZVswXSA+IDEyOCBhbmQgY3R4LmVsYXBzZWQoKSA8IHRfc3dpdGNoOgogICAgICAgICAgICB6LCBiZXN0LCBieiwgbSwgdiA9IHJhY2UocG9vbCwgNTAsIEZJRCwgVHJ1ZSwgMC4xKQogICAgICAgICAgICBrID0gbWF4KDEyOCwgcG9vbC5zaGFwZVswXSAvLyAyKQogICAgICAgICAgICBvID0gdG9wKHosIGJlc3QsIGspCiAgICAgICAgICAgIHBvb2wgPSB6W29dCiAgICAgICAgICAgIGN0eC5sb2coInJ1bmciLCBwb29sLnNoYXBlWzBdLCBmbG9hdChucC5taW4oYmVzdCkpKQogICAgICAgICMgZXh0cmEgbG93LWZpIHN0ZXBzIG9uIHRoZSAxMjggc3Vydml2b3JzIHVudGlsIHN3aXRjaCB0aW1lCiAgICAgICAgd2hpbGUgY3R4LmVsYXBzZWQoKSA8IHRfc3dpdGNoIC0gMTUgYW5kIHBvb2wuc2hhcGVbMF0gPj0gNjQ6CiAgICAgICAgICAgIHosIGJlc3QsIGJ6LCBtLCB2ID0gcmFjZShwb29sLCA0MCwgRklELCBUcnVlLCAwLjA2KQogICAgICAgICAgICBwb29sID0gegogICAgICAgIHBvb2wgPSBwYWQocG9vbCkKICAgIGVsc2U6CiAgICAgICAgcG9vbCA9IFpbOjI1Nl0KICAgICAgICBwb29sID0gcGFkKHBvb2wpCgogICAgIyBmdWxsIGZpZGVsaXR5OiByZS1yYW5rLCB0aGVuIDY0IHN1cnZpdm9ycwogICAgZiwgXyA9IGV2KHBvb2wsIDUwKQogICAgbyA9IHRvcChwb29sLCBmLCA2NCkKICAgIHBvb2wgPSBwb29sW29dCiAgICBtID0gbnAuemVyb3NfbGlrZShwb29sKTsgdiA9IG5wLnplcm9zX2xpa2UocG9vbCkKICAgIHRzdGFydCA9IGN0eC5lbGFwc2VkKCkKICAgIGR1ciA9IG1heChjdHgucmVtYWluaW5nKCksIDEuMCkKICAgIHMgPSAwCiAgICB3aGlsZSBUcnVlOgogICAgICAgIHMgKz0gMQogICAgICAgIGYsIGcgPSBldihwb29sLCA1MCkKICAgICAgICBmcmFjID0gbWluKChjdHguZWxhcHNlZCgpIC0gdHN0YXJ0KSAvIGR1ciwgMS4wKQogICAgICAgIGxyID0gMC4xMiAqICgxIC0gZnJhYykgKyAwLjAxNQogICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgIHN0ZXAgPSBsciAqIGQKICAgICAgICBzdGVwWzosIHRtXSAqPSAwLjMKICAgICAgICBwb29sID0gbnAuY2xpcChwb29sIC0gc3RlcCwgLTE0LCAxNCkK').decode()


def pop_grid(argv):
    i = argv.index("--lb-grid")
    n = int(argv[i + 1])
    if n not in GRIDS:
        raise SystemExit(f"--lb-grid must be one of {sorted(GRIDS)}")
    argv = argv[:i] + argv[i + 2:]
    noextra = "--lb-noextra" in argv
    return n, noextra, [a for a in argv if a != "--lb-noextra"]


def patch_problem(grids):
    """Override the frequency grid of any OpticalSetupProblem built with n_frequencies in grids."""
    import jax.numpy as jnp
    from dfbench.problems import base_problem as bp
    cls = bp.OpticalSetupProblem
    orig = cls.__init__
    assert "n_frequencies" in inspect.signature(orig).parameters

    def __init__(self, *a, **k):
        orig(self, *a, **k)
        n = int(np.asarray(self._frequencies).shape[0])
        if n in grids:
            self._frequencies = jnp.asarray(grids[n], dtype=jnp.asarray(self._frequencies).dtype)
    cls.__init__ = __init__


RUNG = "            z, best, bz, m, v = race(pool, 50, FID, True, 0.1)\n"


def pop_rung(argv):
    """(rung steps, argv without --lb-rung N); BASE's 50 when absent."""
    if "--lb-rung" not in argv:
        return 50, argv
    i = argv.index("--lb-rung")
    r = int(argv[i + 1])
    if not 5 <= r <= 200:
        raise SystemExit("--lb-rung must lie in [5, 200]")
    return r, argv[:i] + argv[i + 2:]


def method_code(n, noextra=False, rung=50):
    code = BASE_CODE
    assert hashlib.sha256(code.encode()).hexdigest() == BASE_SHA, "steered-r14 changed"
    assert code.count("    FID = 10\n") == 1 and code.count(EXTRA) == 1 and code.count(RUNG) == 1
    if rung != 50:
        code = code.replace(RUNG, RUNG.replace("race(pool, 50,", f"race(pool, {rung},"))
    if noextra:
        code = code.replace(EXTRA, "        while False:  # lowband_runner --lb-noextra\n")
    return code.replace("    FID = 10\n", f"    FID = {n}  # lowband_runner grid\n") if n != 10 else code


def main():
    rung, argv = pop_rung(sys.argv[1:])
    n, noextra, argv = pop_grid(argv)
    src = os.environ["LAB_SRC"]
    sys.path.insert(0, os.environ.get("CT1_HX1_DIR", os.path.join(src, "hx1")))
    import context
    context.LOWFI_NFREQ = tuple(sorted(set(context.LOWFI_NFREQ) | {n}))
    if GRIDS[n] is not None:
        patch_problem({n: GRIDS[n]})
    out = argv[argv.index("--out") + 1]
    m = Path(out.rstrip("/") + ".lb") / f"steered-r14-lb{n}{'-noextra' if noextra else ''}.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(method_code(n, noextra, rung))
    grid = "BASE" if GRIDS[n] is None else np.round(GRIDS[n], 1).tolist()
    print(f"lowband_runner: grid {n} = {grid} Hz; noextra {noextra}; rung {rung}; method {m}", flush=True)
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", "0.40", "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner
    hx5_runner.main()


if __name__ == "__main__":
    main()

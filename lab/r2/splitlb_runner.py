#!/usr/bin/env python3
"""R11 splitlb (runner kind): split (i042, lab/r2/split.py) run through lowband_runner's grid and rung options, so its
race (and the 96 late rows' extra low-fi steps) use the 20-108 Hz grid with short rungs (fastrung-lb6, i041: 300 s
-0.120 [-0.151, -0.089], 12/12, level at 1200 s), while split's 32 early rows keep the 1200-s depth. The rest of this
docstring is lowband_runner's.

R2 low-band race (runner kind): BASE (steered-r14) whose low-fidelity race runs on a low-band frequency grid.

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
BASE_SHA = "aca664fc338fbb08d1cc734d7b4718f25a0b4340b4e51cbc3b5615ef2dc01d06"
# lab/r2/split.py (i042 racing module), embedded because runner-kind jobs upload only this script
BASE_CODE = base64.b64decode('IiIiUjkgc3BsaXQ6IEJBU0UgKGdsb2JhbDQwKSB3aG9zZSAxMjggcmFjZSBzdXJ2aXZvcnMgc3BsaXQ6IHRoZSBiZXN0IE5FICgzMikgc3dpdGNoIHRvIGZ1bGwgZmlkZWxpdHkgYXQgb25jZSB3aGlsZQp0aGUgb3RoZXIgOTYga2VlcCBCQVNFJ3MgZXh0cmEgbG93LWZpIHN0ZXBzOyB0aGUgaGFuZC1vdmVyJ3MgNjQgcm93cyBhcmUgdGhlIE5FIGVhcmx5IHJvd3MgKyB0aGUgYmVzdCA2NCAtIE5FIGxhdGUgcm93cy4KCjQtaCBwYWlyIChkb2NzL3Jlc2VhcmNoLzIwMjYtMTEtMzAtbGFiLWIxMHgtNGgubWQpOiBiMTB4IChhbGwgMTI4IHN3aXRjaCBhdCBvbmNlLCBubyBleHRyYSBsb3ctZmkgc3RlcHMpIGhhcyB2YWx1ZXMgb24KMTAvMTAgY2FzZXMgYXQgMTUgYW5kIDMwIG1pbiB3aGVyZSBnbG9iYWw0MCBoYXMgbm9uZSwgYW5kIGxlYWRzIGF0IDEgaCAoLTAuMDM1IFstMC4wNzAsICswLjAwM10pLCBidXQgdHJlbmRzIH4wLjAzCnNoYWxsb3dlciBhdCAyLTQgaCwgc28gdGhlIGV4dHJhIGxvdy1maSBzdGVwcyBwcm9iYWJseSBoZWxwIHBpY2sgdGhlIGxvbmctcnVuIHZhbGxleS4gc3BsaXQga2VlcHMgYm90aDogdGhlIGVhcmx5IHJvd3MKZmlsbCB0aGUgY2hlY2twb2ludHMgYW5kIGRlc2NlbmQgZnJvbSBtaW51dGUgfjMsIHRoZSBsYXRlIHJvd3MgcnVuIEJBU0UncyBleHRyYSBzdGVwcyAoaW50ZXJsZWF2ZWQ6IDQwIGxvdy1maSBzdGVwcyBvbgp0aGUgOTYsIHRoZW4gRVMgZnVsbC1maWRlbGl0eSBzdGVwcyBvbiB0aGUgTkUpIGFuZCBjb21wZXRlIGZvciB0aGUgaGFuZC1vdmVyIGJ5IGEgZnVsbC1maWRlbGl0eSByZS1yYW5rLgpNZWNoYW5pc20gdGVzdGVkOiBlYXJseSBmdWxsLWZpZGVsaXR5IGRlcHRoIG9uIGEgcXVvdGEgb2Ygc3Vydml2b3JzIHdpdGhvdXQgc3RhcnZpbmcgdGhlIGxvbmcgbG93LWZpIHJhY2UgdGhhdCBwaWNrcwp0aGUgdmFsbGV5OyBqdWRnZWQgYXQgMzAwIHMgKHZzIGIxMHggLTAuMDg5KSBhbmQgMTIwMCBzIChsZXZlbCBvciBkZWVwZXIpLCB0aGVuIDQgaCBvbmx5IGFzIGEgZmluYWxpc3QuCiIiIgppbXBvcnQgbnVtcHkgYXMgbnAKCk5FLCBFUyA9IDMyLCAyMAoKZGVmIHNlYXJjaChjdHgpOgogICAgbGIgPSBucC5hc2FycmF5KGN0eC5sYiwgZmxvYXQpOyB1YiA9IG5wLmFzYXJyYXkoY3R4LnViLCBmbG9hdCkKICAgIHNwYW4gPSB1YiAtIGxiCiAgICB0bSA9IG5wLmFzYXJyYXkoY3R4LnR1bmluZ19tYXNrLCBib29sKQogICAgWCA9IG5wLmFzYXJyYXkoY3R4LnRyYW5zcGxhbnRfYWxsKCksIGZsb2F0KQogICAgWCA9IG5wLmNsaXAoWCwgbGIgKyAxZS02ICogc3BhbiwgdWIgLSAxZS02ICogc3BhbikKICAgIFogPSBucC5jbGlwKG5wLmFzYXJyYXkoY3R4LnRvX3ooWCksIGZsb2F0KSwgLTE0LCAxNCkKICAgIFogPSBucC5uYW5fdG9fbnVtKFopCiAgICAjIG9yZGVyIGJ5IGRvbm9yIGxvc3MgaXMgdW5rbm93biBoZXJlOyBrZWVwIGFsbCwgY2FwIGF0IDEwMjQgYnkgcmFuZG9tIHN1YnNldAogICAgbiA9IFouc2hhcGVbMF0KICAgIGlmIG4gPiAxMDI0OgogICAgICAgIGlkeCA9IGN0eC5ybmcuY2hvaWNlKG4sIDEwMjQsIHJlcGxhY2U9RmFsc2UpCiAgICAgICAgWiA9IFpbaWR4XQogICAgZGVmIHBhZChBKToKICAgICAgICByID0gKC1BLnNoYXBlWzBdKSAlIDY0CiAgICAgICAgaWYgcjoKICAgICAgICAgICAgQSA9IG5wLmNvbmNhdGVuYXRlKFtBLCBBW2N0eC5ybmcuaW50ZWdlcnMoMCwgQS5zaGFwZVswXSwgcildXSwgMCkKICAgICAgICByZXR1cm4gQQogICAgWiA9IHBhZChaKQoKICAgIGRlZiBldih6LCBmaWQpOgogICAgICAgIGlmIGZpZCA+PSA1MDoKICAgICAgICAgICAgZiwgZyA9IGN0eC5ldmFsX3ooeikKICAgICAgICBlbHNlOgogICAgICAgICAgICBmLCBnID0gY3R4LmV2YWxfel9sb3dmaSh6LCBmaWQpCiAgICAgICAgZiA9IG5wLm5hbl90b19udW0obnAuYXNhcnJheShmLCBmbG9hdCksIG5hbj0xZTMsIHBvc2luZj0xZTMsIG5lZ2luZj0xZTMpCiAgICAgICAgZyA9IG5wLm5hbl90b19udW0obnAuYXNhcnJheShnLCBmbG9hdCkpCiAgICAgICAgcmV0dXJuIGYsIGcKCiAgICBkZWYgcmFjZSh6LCBzdGVwcywgZmlkLCBmcmVlemUsIGxyLCBtPU5vbmUsIHY9Tm9uZSk6CiAgICAgICAgaWYgbSBpcyBOb25lOgogICAgICAgICAgICBtID0gbnAuemVyb3NfbGlrZSh6KTsgdiA9IG5wLnplcm9zX2xpa2UoeikKICAgICAgICBiZXN0ID0gbnAuZnVsbCh6LnNoYXBlWzBdLCBucC5pbmYpCiAgICAgICAgYnogPSB6LmNvcHkoKQogICAgICAgIGZvciBzIGluIHJhbmdlKDEsIHN0ZXBzICsgMSk6CiAgICAgICAgICAgIGYsIGcgPSBldih6LCBmaWQpCiAgICAgICAgICAgIGltcCA9IGYgPCBiZXN0CiAgICAgICAgICAgIGJlc3QgPSBucC53aGVyZShpbXAsIGYsIGJlc3QpCiAgICAgICAgICAgIGJ6W2ltcF0gPSB6W2ltcF0KICAgICAgICAgICAgaWYgZnJlZXplOgogICAgICAgICAgICAgICAgZyA9IGcuY29weSgpOyBnWzosIHRtXSA9IDAuMAogICAgICAgICAgICBtLCB2LCBkID0gY3R4LmFkYW0obSwgdiwgZywgcykKICAgICAgICAgICAgc3RlcCA9IGxyICogZAogICAgICAgICAgICBpZiBub3QgZnJlZXplOgogICAgICAgICAgICAgICAgc3RlcCA9IHN0ZXAuY29weSgpOyBzdGVwWzosIHRtXSAqPSAwLjMKICAgICAgICAgICAgeiA9IG5wLmNsaXAoeiAtIHN0ZXAsIC0xNCwgMTQpCiAgICAgICAgICAgIGlmIGN0eC5yZW1haW5pbmcoKSA8IDI6CiAgICAgICAgICAgICAgICBicmVhawogICAgICAgIHJldHVybiB6LCBiZXN0LCBieiwgbSwgdgoKICAgIGRlZiB0b3Aoeiwgc2NvcmUsIGspOgogICAgICAgIG8gPSBucC5hcmdzb3J0KHNjb3JlKVs6a10KICAgICAgICByZXR1cm4gbwoKICAgIEUgPSBOb25lCiAgICB1c2VfbG93ID0gY3R4LnJlbWFpbmluZygpID4gMzMwCiAgICBGSUQgPSAxMAogICAgaWYgdXNlX2xvdzoKICAgICAgICB0MCA9IGN0eC5lbGFwc2VkKCkKICAgICAgICAjIGZpcnN0IGNhbGwgYnVpbGRzIHRoZSBsb3ctZmlkZWxpdHkgZW5naW5lCiAgICAgICAgZXYoWls6NjRdLCBGSUQpCiAgICAgICAgdF9zd2l0Y2ggPSBjdHguZWxhcHNlZCgpICsgMC41ICogY3R4LnJlbWFpbmluZygpCiAgICAgICAgcG9vbCA9IFoKICAgICAgICB3aGlsZSBwb29sLnNoYXBlWzBdID4gMTI4IGFuZCBjdHguZWxhcHNlZCgpIDwgdF9zd2l0Y2g6CiAgICAgICAgICAgIHosIGJlc3QsIGJ6LCBtLCB2ID0gcmFjZShwb29sLCA1MCwgRklELCBUcnVlLCAwLjEpCiAgICAgICAgICAgIGsgPSBtYXgoMTI4LCBwb29sLnNoYXBlWzBdIC8vIDIpCiAgICAgICAgICAgIG8gPSB0b3AoeiwgYmVzdCwgaykKICAgICAgICAgICAgcG9vbCA9IHpbb10KICAgICAgICAgICAgY3R4LmxvZygicnVuZyIsIHBvb2wuc2hhcGVbMF0sIGZsb2F0KG5wLm1pbihiZXN0KSkpCiAgICAgICAgIyBzcGxpdDogdGhlIGJlc3QgTkUgc3Vydml2b3JzIGRlc2NlbmQgYXQgZnVsbCBmaWRlbGl0eSBub3c7IHRoZSByZXN0IGtlZXAgQkFTRSdzIGV4dHJhIGxvdy1maSBzdGVwcwogICAgICAgIGlmIHBvb2wuc2hhcGVbMF0gPj0gTkUgKyA2NDoKICAgICAgICAgICAgRSwgcG9vbCA9IHBvb2xbOk5FXSwgcG9vbFtORTpdCiAgICAgICAgICAgIG1lID0gbnAuemVyb3NfbGlrZShFKTsgdmUgPSBucC56ZXJvc19saWtlKEUpCiAgICAgICAgICAgIHNlLCB0ZTAgPSAwLCBjdHguZWxhcHNlZCgpCiAgICAgICAgICAgIGN0eC5sb2coInNwbGl0OiBlYXJseSIsIEUuc2hhcGVbMF0sICJsYXRlIiwgcG9vbC5zaGFwZVswXSkKICAgICAgICB3aGlsZSBjdHguZWxhcHNlZCgpIDwgdF9zd2l0Y2ggLSAxNSBhbmQgcG9vbC5zaGFwZVswXSA+PSA2NDoKICAgICAgICAgICAgeiwgYmVzdCwgYnosIG0sIHYgPSByYWNlKHBvb2wsIDQwLCBGSUQsIFRydWUsIDAuMDYpCiAgICAgICAgICAgIHBvb2wgPSB6CiAgICAgICAgICAgIGlmIEUgaXMgbm90IE5vbmU6CiAgICAgICAgICAgICAgICBmb3IgXyBpbiByYW5nZShFUyk6CiAgICAgICAgICAgICAgICAgICAgc2UgKz0gMQogICAgICAgICAgICAgICAgICAgIGYsIGcgPSBldihFLCA1MCkKICAgICAgICAgICAgICAgICAgICBsciA9IDAuMTIgKiAoMSAtIG1pbigoY3R4LmVsYXBzZWQoKSAtIHRlMCkgLyBtYXgodF9zd2l0Y2ggLSB0ZTAsIDEuMCksIDEuMCkpICsgMC4wMTUKICAgICAgICAgICAgICAgICAgICBtZSwgdmUsIGQgPSBjdHguYWRhbShtZSwgdmUsIGcsIHNlKQogICAgICAgICAgICAgICAgICAgIHN0ZXAgPSBsciAqIGQKICAgICAgICAgICAgICAgICAgICBzdGVwWzosIHRtXSAqPSAwLjMKICAgICAgICAgICAgICAgICAgICBFID0gbnAuY2xpcChFIC0gc3RlcCwgLTE0LCAxNCkKICAgICAgICBwb29sID0gcGFkKHBvb2wpCiAgICBlbHNlOgogICAgICAgIHBvb2wgPSBaWzoyNTZdCiAgICAgICAgcG9vbCA9IHBhZChwb29sKQoKICAgICMgZnVsbCBmaWRlbGl0eTogcmUtcmFuaywgdGhlbiA2NCBzdXJ2aXZvcnMgKHNwbGl0OiBhbGwgZWFybHkgcm93cyArIHRoZSBiZXN0IG9mIHRoZSBsYXRlIHJvd3MpCiAgICBmLCBfID0gZXYocG9vbCwgNTApCiAgICBpZiBFIGlzIE5vbmU6CiAgICAgICAgbyA9IHRvcChwb29sLCBmLCA2NCkKICAgICAgICBwb29sID0gcG9vbFtvXQogICAgZWxzZToKICAgICAgICBwb29sID0gbnAuY29uY2F0ZW5hdGUoW0UsIHBvb2xbdG9wKHBvb2wsIGYsIDY0IC0gRS5zaGFwZVswXSldXSwgMCkKICAgIG0gPSBucC56ZXJvc19saWtlKHBvb2wpOyB2ID0gbnAuemVyb3NfbGlrZShwb29sKQogICAgdHN0YXJ0ID0gY3R4LmVsYXBzZWQoKQogICAgZHVyID0gbWF4KGN0eC5yZW1haW5pbmcoKSwgMS4wKQogICAgcyA9IDAKICAgIHdoaWxlIFRydWU6CiAgICAgICAgcyArPSAxCiAgICAgICAgZiwgZyA9IGV2KHBvb2wsIDUwKQogICAgICAgIGZyYWMgPSBtaW4oKGN0eC5lbGFwc2VkKCkgLSB0c3RhcnQpIC8gZHVyLCAxLjApCiAgICAgICAgbHIgPSAwLjEyICogKDEgLSBmcmFjKSArIDAuMDE1CiAgICAgICAgbSwgdiwgZCA9IGN0eC5hZGFtKG0sIHYsIGcsIHMpCiAgICAgICAgc3RlcCA9IGxyICogZAogICAgICAgIHN0ZXBbOiwgdG1dICo9IDAuMwogICAgICAgIHBvb2wgPSBucC5jbGlwKHBvb2wgLSBzdGVwLCAtMTQsIDE0KQo=').decode()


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
    m = Path(out.rstrip("/") + ".lb") / f"split-lb{n}{'-noextra' if noextra else ''}.py"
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

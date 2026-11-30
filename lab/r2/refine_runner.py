#!/usr/bin/env python3
"""R7 refinement halving (runner kind): BASE (global40: steered-r14 race, hand-over, S2fTX) whose S2fTX refinement,
at progress HALVE_AT, restarts the HALVE_K worst committed lineages from the leading lineage's best point.

Rounds 2-6 (docs/research/2026-11-30-lab-r*): no change to which starts survive BASE's race ended runs deeper at
1200 s; the valley is fixed at the hand-over, when S2fTX commits 4 distinct rows, and the remaining 0.6 of the budget
refines all 4 while only the best counts (atlas: at run end the median row sits ~0.09 above the run's best). Successive
halving over the committed lineages (Li et al., Hyperband) moves that compute to the leading valley. At HALVE_AT (before
S2fT's solo fork at 0.75, where each lineage gains an annealing clone), live lineages are ranked by best merit; each of
the HALVE_K worst gets z = leader's best_z + RESCUE_NOISE * N(0, 1) (S2fT's rescue noise, in the chart), zero Adam
moments, and the leader's best as its own best. Everything else is BASE, call for call, until HALVE_AT.
Mechanism tested: does the lead at HALVE_AT predict the final winner, i.e. is depth better spent polishing the leading
valley with three more chains than keeping four valleys alive? Judged by d at 1200 s and by basins (a gain should be
same-basin polish of BASE's valley; any valley change is a cost).

    python refine_runner.py [--halve-at 0.60] [--halve-k 2] <CT1/S2fTX flags>     (LAB_SRC = deployed src/ root)
"""
import base64
import hashlib
import os
import sys
from pathlib import Path

import numpy as np

BASE_SHA = "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f"
BASE_CODE = base64.b64decode('aW1wb3J0IG51bXB5IGFzIG5wCgpkZWYgc2VhcmNoKGN0eCk6CiAgICBsYiA9IG5wLmFzYXJyYXkoY3R4LmxiLCBmbG9hdCk7IHViID0gbnAuYXNhcnJheShjdHgudWIsIGZsb2F0KQogICAgc3BhbiA9IHViIC0gbGIKICAgIHRtID0gbnAuYXNhcnJheShjdHgudHVuaW5nX21hc2ssIGJvb2wpCiAgICBYID0gbnAuYXNhcnJheShjdHgudHJhbnNwbGFudF9hbGwoKSwgZmxvYXQpCiAgICBYID0gbnAuY2xpcChYLCBsYiArIDFlLTYgKiBzcGFuLCB1YiAtIDFlLTYgKiBzcGFuKQogICAgWiA9IG5wLmNsaXAobnAuYXNhcnJheShjdHgudG9feihYKSwgZmxvYXQpLCAtMTQsIDE0KQogICAgWiA9IG5wLm5hbl90b19udW0oWikKICAgICMgb3JkZXIgYnkgZG9ub3IgbG9zcyBpcyB1bmtub3duIGhlcmU7IGtlZXAgYWxsLCBjYXAgYXQgMTAyNCBieSByYW5kb20gc3Vic2V0CiAgICBuID0gWi5zaGFwZVswXQogICAgaWYgbiA+IDEwMjQ6CiAgICAgICAgaWR4ID0gY3R4LnJuZy5jaG9pY2UobiwgMTAyNCwgcmVwbGFjZT1GYWxzZSkKICAgICAgICBaID0gWltpZHhdCiAgICBkZWYgcGFkKEEpOgogICAgICAgIHIgPSAoLUEuc2hhcGVbMF0pICUgNjQKICAgICAgICBpZiByOgogICAgICAgICAgICBBID0gbnAuY29uY2F0ZW5hdGUoW0EsIEFbY3R4LnJuZy5pbnRlZ2VycygwLCBBLnNoYXBlWzBdLCByKV1dLCAwKQogICAgICAgIHJldHVybiBBCiAgICBaID0gcGFkKFopCgogICAgZGVmIGV2KHosIGZpZCk6CiAgICAgICAgaWYgZmlkID49IDUwOgogICAgICAgICAgICBmLCBnID0gY3R4LmV2YWxfeih6KQogICAgICAgIGVsc2U6CiAgICAgICAgICAgIGYsIGcgPSBjdHguZXZhbF96X2xvd2ZpKHosIGZpZCkKICAgICAgICBmID0gbnAubmFuX3RvX251bShucC5hc2FycmF5KGYsIGZsb2F0KSwgbmFuPTFlMywgcG9zaW5mPTFlMywgbmVnaW5mPTFlMykKICAgICAgICBnID0gbnAubmFuX3RvX251bShucC5hc2FycmF5KGcsIGZsb2F0KSkKICAgICAgICByZXR1cm4gZiwgZwoKICAgIGRlZiByYWNlKHosIHN0ZXBzLCBmaWQsIGZyZWV6ZSwgbHIsIG09Tm9uZSwgdj1Ob25lKToKICAgICAgICBpZiBtIGlzIE5vbmU6CiAgICAgICAgICAgIG0gPSBucC56ZXJvc19saWtlKHopOyB2ID0gbnAuemVyb3NfbGlrZSh6KQogICAgICAgIGJlc3QgPSBucC5mdWxsKHouc2hhcGVbMF0sIG5wLmluZikKICAgICAgICBieiA9IHouY29weSgpCiAgICAgICAgZm9yIHMgaW4gcmFuZ2UoMSwgc3RlcHMgKyAxKToKICAgICAgICAgICAgZiwgZyA9IGV2KHosIGZpZCkKICAgICAgICAgICAgaW1wID0gZiA8IGJlc3QKICAgICAgICAgICAgYmVzdCA9IG5wLndoZXJlKGltcCwgZiwgYmVzdCkKICAgICAgICAgICAgYnpbaW1wXSA9IHpbaW1wXQogICAgICAgICAgICBpZiBmcmVlemU6CiAgICAgICAgICAgICAgICBnID0gZy5jb3B5KCk7IGdbOiwgdG1dID0gMC4wCiAgICAgICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgICAgICBzdGVwID0gbHIgKiBkCiAgICAgICAgICAgIGlmIG5vdCBmcmVlemU6CiAgICAgICAgICAgICAgICBzdGVwID0gc3RlcC5jb3B5KCk7IHN0ZXBbOiwgdG1dICo9IDAuMwogICAgICAgICAgICB6ID0gbnAuY2xpcCh6IC0gc3RlcCwgLTE0LCAxNCkKICAgICAgICAgICAgaWYgY3R4LnJlbWFpbmluZygpIDwgMjoKICAgICAgICAgICAgICAgIGJyZWFrCiAgICAgICAgcmV0dXJuIHosIGJlc3QsIGJ6LCBtLCB2CgogICAgZGVmIHRvcCh6LCBzY29yZSwgayk6CiAgICAgICAgbyA9IG5wLmFyZ3NvcnQoc2NvcmUpWzprXQogICAgICAgIHJldHVybiBvCgogICAgdXNlX2xvdyA9IGN0eC5yZW1haW5pbmcoKSA+IDMzMAogICAgRklEID0gMTAKICAgIGlmIHVzZV9sb3c6CiAgICAgICAgdDAgPSBjdHguZWxhcHNlZCgpCiAgICAgICAgIyBmaXJzdCBjYWxsIGJ1aWxkcyB0aGUgbG93LWZpZGVsaXR5IGVuZ2luZQogICAgICAgIGV2KFpbOjY0XSwgRklEKQogICAgICAgIHRfc3dpdGNoID0gY3R4LmVsYXBzZWQoKSArIDAuNSAqIGN0eC5yZW1haW5pbmcoKQogICAgICAgIHBvb2wgPSBaCiAgICAgICAgd2hpbGUgcG9vbC5zaGFwZVswXSA+IDEyOCBhbmQgY3R4LmVsYXBzZWQoKSA8IHRfc3dpdGNoOgogICAgICAgICAgICB6LCBiZXN0LCBieiwgbSwgdiA9IHJhY2UocG9vbCwgNTAsIEZJRCwgVHJ1ZSwgMC4xKQogICAgICAgICAgICBrID0gbWF4KDEyOCwgcG9vbC5zaGFwZVswXSAvLyAyKQogICAgICAgICAgICBvID0gdG9wKHosIGJlc3QsIGspCiAgICAgICAgICAgIHBvb2wgPSB6W29dCiAgICAgICAgICAgIGN0eC5sb2coInJ1bmciLCBwb29sLnNoYXBlWzBdLCBmbG9hdChucC5taW4oYmVzdCkpKQogICAgICAgICMgZXh0cmEgbG93LWZpIHN0ZXBzIG9uIHRoZSAxMjggc3Vydml2b3JzIHVudGlsIHN3aXRjaCB0aW1lCiAgICAgICAgd2hpbGUgY3R4LmVsYXBzZWQoKSA8IHRfc3dpdGNoIC0gMTUgYW5kIHBvb2wuc2hhcGVbMF0gPj0gNjQ6CiAgICAgICAgICAgIHosIGJlc3QsIGJ6LCBtLCB2ID0gcmFjZShwb29sLCA0MCwgRklELCBUcnVlLCAwLjA2KQogICAgICAgICAgICBwb29sID0gegogICAgICAgIHBvb2wgPSBwYWQocG9vbCkKICAgIGVsc2U6CiAgICAgICAgcG9vbCA9IFpbOjI1Nl0KICAgICAgICBwb29sID0gcGFkKHBvb2wpCgogICAgIyBmdWxsIGZpZGVsaXR5OiByZS1yYW5rLCB0aGVuIDY0IHN1cnZpdm9ycwogICAgZiwgXyA9IGV2KHBvb2wsIDUwKQogICAgbyA9IHRvcChwb29sLCBmLCA2NCkKICAgIHBvb2wgPSBwb29sW29dCiAgICBtID0gbnAuemVyb3NfbGlrZShwb29sKTsgdiA9IG5wLnplcm9zX2xpa2UocG9vbCkKICAgIHRzdGFydCA9IGN0eC5lbGFwc2VkKCkKICAgIGR1ciA9IG1heChjdHgucmVtYWluaW5nKCksIDEuMCkKICAgIHMgPSAwCiAgICB3aGlsZSBUcnVlOgogICAgICAgIHMgKz0gMQogICAgICAgIGYsIGcgPSBldihwb29sLCA1MCkKICAgICAgICBmcmFjID0gbWluKChjdHguZWxhcHNlZCgpIC0gdHN0YXJ0KSAvIGR1ciwgMS4wKQogICAgICAgIGxyID0gMC4xMiAqICgxIC0gZnJhYykgKyAwLjAxNQogICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgIHN0ZXAgPSBsciAqIGQKICAgICAgICBzdGVwWzosIHRtXSAqPSAwLjMKICAgICAgICBwb29sID0gbnAuY2xpcChwb29sIC0gc3RlcCwgLTE0LCAxNCkK').decode()


def pop_flags(argv):
    at, k, out, i = 0.60, 2, [], 0
    while i < len(argv):
        if argv[i] == "--halve-at":
            at, i = float(argv[i + 1]), i + 2
        elif argv[i] == "--halve-k":
            k, i = int(argv[i + 1]), i + 2
        else:
            out.append(argv[i]); i += 1
    if not 0.40 < at < 0.75 or k < 1:
        raise SystemExit("--halve-at must lie in (0.40, 0.75) (after the 0.40 commit, before the 0.75 solo fork); k >= 1")
    return at, k, out


def halve(state, live, leader_noise, k):
    """New (z, m, v, best, best_z, dead) with the k worst live rows restarted from the best live row; returns
    (state, moved rows). leader_noise(n) -> (n, dim) noise in the chart."""
    z, m, v, best, best_z, dead = (np.array(a, copy=True) for a in state)
    rows = np.flatnonzero(live & np.isfinite(best))
    if len(rows) < 2:
        return (z, m, v, best, best_z, dead), []
    order = rows[np.argsort(best[rows], kind="stable")]
    lead, worst = order[0], order[::-1][:min(k, len(order) - 1)]
    z[worst] = best_z[lead] + leader_noise(len(worst))
    m[worst], v[worst] = 0.0, 0.0
    best[worst], best_z[worst] = best[lead], best_z[lead]
    return (z, m, v, best, best_z, dead), [int(w) for w in worst]


def install(at, k):
    import s2ft_base as B
    import s2ftx
    orig = s2ftx.S2fTX._after_dispatch
    done = {}

    def _after_dispatch(self, state, before, live):
        state = orig(self, state, before, live)
        if "t" not in done and self.obj.budget_progress_fraction >= at:
            n = len(np.asarray(state[0])[0])
            noise = lambda c: B.RESCUE_NOISE * self.rng.standard_normal((c, n))  # noqa: E731
            state, moved = halve(state, np.asarray(live, bool), noise, k)
            state = (np.asarray(self._wrap(state[0])),) + tuple(state[1:])
            done["t"] = self.obj.budget_progress_fraction
            self.stats["halve"] = dict(prog=done["t"], moved=moved, best=np.round(state[3], 4).tolist())
            self._log(f"halve prog {done['t']:.3f}: rows {moved} restarted from the leader, best "
                      f"{np.round(state[3][np.asarray(live, bool)], 4).tolist()}")
        return state
    s2ftx.S2fTX._after_dispatch = _after_dispatch


def main():
    at, k, argv = pop_flags(sys.argv[1:])
    src = os.environ["LAB_SRC"]
    out = argv[argv.index("--out") + 1]
    m = Path(out.rstrip("/") + ".halve") / "steered-r14.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(BASE_CODE)
    assert hashlib.sha256(m.read_bytes()).hexdigest() == BASE_SHA
    install(at, k)
    print(f"refine_runner: halve at {at}, k {k}; racing module = BASE {BASE_SHA[:12]}", flush=True)
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", "0.40", "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner
    hx5_runner.main()


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""R10 valleypick (runner kind): BASE (global40) whose hand-over pick (16 of the race's 64 rows) and 4-row S2fTX commit
keep rows from distinct power-route valleys first, then fill by merit.

Offline check (lab/analysis/commit_valleys.py, 56 recorded runs, `lab basins` share criterion): the commit fixes the
valley (final valley among the committed rows in 56/56); the 4 committed rows span only 2.5 valleys on average (all
distinct in 10/56); the run ends in the commit leader's valley in 38/56; the case's deepest known valley is missing
from the commit in 11/37 runs (median gap 0.095 vs 0.038 when present). Both selections use "distinct lineage" = RMS
u-distance >= 0.05, but valleys separate at ~0.4: on 331 committed-row pairs RMS u-distance separates valleys with AUC
0.974, and at 0.45 99 % of different-valley pairs and 9 % of same-valley pairs count as distinct.
Here both selections take rows in merit order that are >= VALLEY_U (0.45) from every kept row, then fill by merit with
the usual 0.05 lineage rule. Everything else is BASE, call for call.
Mechanism tested: the 4 refined rows cover more valleys, so the deepest valley is committed more often and the final
pick among committed rows (by refinement) can choose it. Judged by valley changes to deeper basins at 1200 s.

    python valley_runner.py [--valley-u 0.45] <CT1/S2fTX flags>     (LAB_SRC = deployed src/ root)
"""
import base64
import hashlib
import os
import sys
from pathlib import Path

import numpy as np

BASE_SHA = "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f"
BASE_CODE = base64.b64decode('aW1wb3J0IG51bXB5IGFzIG5wCgpkZWYgc2VhcmNoKGN0eCk6CiAgICBsYiA9IG5wLmFzYXJyYXkoY3R4LmxiLCBmbG9hdCk7IHViID0gbnAuYXNhcnJheShjdHgudWIsIGZsb2F0KQogICAgc3BhbiA9IHViIC0gbGIKICAgIHRtID0gbnAuYXNhcnJheShjdHgudHVuaW5nX21hc2ssIGJvb2wpCiAgICBYID0gbnAuYXNhcnJheShjdHgudHJhbnNwbGFudF9hbGwoKSwgZmxvYXQpCiAgICBYID0gbnAuY2xpcChYLCBsYiArIDFlLTYgKiBzcGFuLCB1YiAtIDFlLTYgKiBzcGFuKQogICAgWiA9IG5wLmNsaXAobnAuYXNhcnJheShjdHgudG9feihYKSwgZmxvYXQpLCAtMTQsIDE0KQogICAgWiA9IG5wLm5hbl90b19udW0oWikKICAgICMgb3JkZXIgYnkgZG9ub3IgbG9zcyBpcyB1bmtub3duIGhlcmU7IGtlZXAgYWxsLCBjYXAgYXQgMTAyNCBieSByYW5kb20gc3Vic2V0CiAgICBuID0gWi5zaGFwZVswXQogICAgaWYgbiA+IDEwMjQ6CiAgICAgICAgaWR4ID0gY3R4LnJuZy5jaG9pY2UobiwgMTAyNCwgcmVwbGFjZT1GYWxzZSkKICAgICAgICBaID0gWltpZHhdCiAgICBkZWYgcGFkKEEpOgogICAgICAgIHIgPSAoLUEuc2hhcGVbMF0pICUgNjQKICAgICAgICBpZiByOgogICAgICAgICAgICBBID0gbnAuY29uY2F0ZW5hdGUoW0EsIEFbY3R4LnJuZy5pbnRlZ2VycygwLCBBLnNoYXBlWzBdLCByKV1dLCAwKQogICAgICAgIHJldHVybiBBCiAgICBaID0gcGFkKFopCgogICAgZGVmIGV2KHosIGZpZCk6CiAgICAgICAgaWYgZmlkID49IDUwOgogICAgICAgICAgICBmLCBnID0gY3R4LmV2YWxfeih6KQogICAgICAgIGVsc2U6CiAgICAgICAgICAgIGYsIGcgPSBjdHguZXZhbF96X2xvd2ZpKHosIGZpZCkKICAgICAgICBmID0gbnAubmFuX3RvX251bShucC5hc2FycmF5KGYsIGZsb2F0KSwgbmFuPTFlMywgcG9zaW5mPTFlMywgbmVnaW5mPTFlMykKICAgICAgICBnID0gbnAubmFuX3RvX251bShucC5hc2FycmF5KGcsIGZsb2F0KSkKICAgICAgICByZXR1cm4gZiwgZwoKICAgIGRlZiByYWNlKHosIHN0ZXBzLCBmaWQsIGZyZWV6ZSwgbHIsIG09Tm9uZSwgdj1Ob25lKToKICAgICAgICBpZiBtIGlzIE5vbmU6CiAgICAgICAgICAgIG0gPSBucC56ZXJvc19saWtlKHopOyB2ID0gbnAuemVyb3NfbGlrZSh6KQogICAgICAgIGJlc3QgPSBucC5mdWxsKHouc2hhcGVbMF0sIG5wLmluZikKICAgICAgICBieiA9IHouY29weSgpCiAgICAgICAgZm9yIHMgaW4gcmFuZ2UoMSwgc3RlcHMgKyAxKToKICAgICAgICAgICAgZiwgZyA9IGV2KHosIGZpZCkKICAgICAgICAgICAgaW1wID0gZiA8IGJlc3QKICAgICAgICAgICAgYmVzdCA9IG5wLndoZXJlKGltcCwgZiwgYmVzdCkKICAgICAgICAgICAgYnpbaW1wXSA9IHpbaW1wXQogICAgICAgICAgICBpZiBmcmVlemU6CiAgICAgICAgICAgICAgICBnID0gZy5jb3B5KCk7IGdbOiwgdG1dID0gMC4wCiAgICAgICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgICAgICBzdGVwID0gbHIgKiBkCiAgICAgICAgICAgIGlmIG5vdCBmcmVlemU6CiAgICAgICAgICAgICAgICBzdGVwID0gc3RlcC5jb3B5KCk7IHN0ZXBbOiwgdG1dICo9IDAuMwogICAgICAgICAgICB6ID0gbnAuY2xpcCh6IC0gc3RlcCwgLTE0LCAxNCkKICAgICAgICAgICAgaWYgY3R4LnJlbWFpbmluZygpIDwgMjoKICAgICAgICAgICAgICAgIGJyZWFrCiAgICAgICAgcmV0dXJuIHosIGJlc3QsIGJ6LCBtLCB2CgogICAgZGVmIHRvcCh6LCBzY29yZSwgayk6CiAgICAgICAgbyA9IG5wLmFyZ3NvcnQoc2NvcmUpWzprXQogICAgICAgIHJldHVybiBvCgogICAgdXNlX2xvdyA9IGN0eC5yZW1haW5pbmcoKSA+IDMzMAogICAgRklEID0gMTAKICAgIGlmIHVzZV9sb3c6CiAgICAgICAgdDAgPSBjdHguZWxhcHNlZCgpCiAgICAgICAgIyBmaXJzdCBjYWxsIGJ1aWxkcyB0aGUgbG93LWZpZGVsaXR5IGVuZ2luZQogICAgICAgIGV2KFpbOjY0XSwgRklEKQogICAgICAgIHRfc3dpdGNoID0gY3R4LmVsYXBzZWQoKSArIDAuNSAqIGN0eC5yZW1haW5pbmcoKQogICAgICAgIHBvb2wgPSBaCiAgICAgICAgd2hpbGUgcG9vbC5zaGFwZVswXSA+IDEyOCBhbmQgY3R4LmVsYXBzZWQoKSA8IHRfc3dpdGNoOgogICAgICAgICAgICB6LCBiZXN0LCBieiwgbSwgdiA9IHJhY2UocG9vbCwgNTAsIEZJRCwgVHJ1ZSwgMC4xKQogICAgICAgICAgICBrID0gbWF4KDEyOCwgcG9vbC5zaGFwZVswXSAvLyAyKQogICAgICAgICAgICBvID0gdG9wKHosIGJlc3QsIGspCiAgICAgICAgICAgIHBvb2wgPSB6W29dCiAgICAgICAgICAgIGN0eC5sb2coInJ1bmciLCBwb29sLnNoYXBlWzBdLCBmbG9hdChucC5taW4oYmVzdCkpKQogICAgICAgICMgZXh0cmEgbG93LWZpIHN0ZXBzIG9uIHRoZSAxMjggc3Vydml2b3JzIHVudGlsIHN3aXRjaCB0aW1lCiAgICAgICAgd2hpbGUgY3R4LmVsYXBzZWQoKSA8IHRfc3dpdGNoIC0gMTUgYW5kIHBvb2wuc2hhcGVbMF0gPj0gNjQ6CiAgICAgICAgICAgIHosIGJlc3QsIGJ6LCBtLCB2ID0gcmFjZShwb29sLCA0MCwgRklELCBUcnVlLCAwLjA2KQogICAgICAgICAgICBwb29sID0gegogICAgICAgIHBvb2wgPSBwYWQocG9vbCkKICAgIGVsc2U6CiAgICAgICAgcG9vbCA9IFpbOjI1Nl0KICAgICAgICBwb29sID0gcGFkKHBvb2wpCgogICAgIyBmdWxsIGZpZGVsaXR5OiByZS1yYW5rLCB0aGVuIDY0IHN1cnZpdm9ycwogICAgZiwgXyA9IGV2KHBvb2wsIDUwKQogICAgbyA9IHRvcChwb29sLCBmLCA2NCkKICAgIHBvb2wgPSBwb29sW29dCiAgICBtID0gbnAuemVyb3NfbGlrZShwb29sKTsgdiA9IG5wLnplcm9zX2xpa2UocG9vbCkKICAgIHRzdGFydCA9IGN0eC5lbGFwc2VkKCkKICAgIGR1ciA9IG1heChjdHgucmVtYWluaW5nKCksIDEuMCkKICAgIHMgPSAwCiAgICB3aGlsZSBUcnVlOgogICAgICAgIHMgKz0gMQogICAgICAgIGYsIGcgPSBldihwb29sLCA1MCkKICAgICAgICBmcmFjID0gbWluKChjdHguZWxhcHNlZCgpIC0gdHN0YXJ0KSAvIGR1ciwgMS4wKQogICAgICAgIGxyID0gMC4xMiAqICgxIC0gZnJhYykgKyAwLjAxNQogICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgIHN0ZXAgPSBsciAqIGQKICAgICAgICBzdGVwWzosIHRtXSAqPSAwLjMKICAgICAgICBwb29sID0gbnAuY2xpcChwb29sIC0gc3RlcCwgLTE0LCAxNCkK').decode()
LINEAGE_U = 0.05


def pop_flags(argv):
    if "--valley-u" not in argv:
        return 0.45, argv
    i = argv.index("--valley-u")
    u = float(argv[i + 1])
    if not 0.05 < u < 1.0:
        raise SystemExit("--valley-u must lie in (0.05, 1)")
    return u, argv[:i] + argv[i + 2:]


def sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * np.asarray(z, float)))


def valley_order(merits, z, k, valley_u, lineage_u=LINEAGE_U, locked_only=False):
    """Up to k row indices: in merit order, rows >= valley_u (RMS u) from every kept row; then fill in merit order
    with rows >= lineage_u from every kept row. locked_only: only rows with merit < 0 (S2fT's commit rule)."""
    m = np.asarray(merits, float)
    u = sigmoid(z)
    order = [int(i) for i in np.argsort(m, kind="stable") if np.isfinite(m[i]) and (not locked_only or m[i] < 0.0)]
    keep = []
    for radius in (valley_u, lineage_u):
        for i in order:
            if len(keep) == k:
                return keep
            if i not in keep and all(np.sqrt(np.mean((u[i] - u[j]) ** 2)) >= radius for j in keep):
                keep.append(i)
    return keep


def install(valley_u):
    import algo
    import global_phase
    tr_pick = global_phase.Tracker.pick
    commit_orig = algo.commit_rows

    def pick(self, k=global_phase.N_CHAINS, min_u=None):
        m, z = (self.idx_m, self.idx_z) if self.idx_m is not None else (self.top_m, self.top_z)
        if z is None or not len(m):
            return tr_pick(self, k)
        rows = valley_order(m, z, k, valley_u)
        rows += [int(i) for i in np.argsort(m, kind="stable") if int(i) not in rows][:k - len(rows)]
        n_valleys = len(valley_order(m, z, k, valley_u, lineage_u=valley_u))
        info = dict(source="per-index" if self.idx_m is not None else "top-buffer", n_distinct=n_valleys,
                    valley_u=valley_u, locked_lineages=len(commit_orig(m, z, len(m), LINEAGE_U)))
        return z[rows], m[rows], info

    def commit_rows(best, best_z, k, min_u):
        return valley_order(best, best_z, k, valley_u, max(min_u, LINEAGE_U), locked_only=True)

    algo.commit_rows = commit_rows
    global_phase.Tracker.pick = pick


def main():
    valley_u, argv = pop_flags(sys.argv[1:])
    src = os.environ["LAB_SRC"]
    out = argv[argv.index("--out") + 1]
    m = Path(out.rstrip("/") + ".valley") / "steered-r14.py"
    m.parent.mkdir(parents=True, exist_ok=True)
    m.write_text(BASE_CODE)
    assert hashlib.sha256(m.read_bytes()).hexdigest() == BASE_SHA
    x = os.path.join(src, "hx5")
    sys.path.insert(0, x)
    sys.argv = [os.path.join(x, "hx5_runner.py"), "--policy", "global", "--global-frac", "0.40", "--threshold",
                "-0.3", "--steered", str(m)] + argv
    import hx5_runner  # puts the CT1 directory on sys.path
    install(valley_u)
    print(f"valley_runner: hand-over pick and commit distinct at RMS u >= {valley_u} first", flush=True)
    hx5_runner.main()


if __name__ == "__main__":
    main()

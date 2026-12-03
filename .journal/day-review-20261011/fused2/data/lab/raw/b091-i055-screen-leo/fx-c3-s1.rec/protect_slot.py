"""BASE with one competitive basin protected at commit."""
import base64
import hashlib
import os
import sys
from pathlib import Path

import numpy as np

BASE_SHA = "1abced0fd777b7ff86a46c32667a229b13541b90cddee94b8f809e1ec408b97f"
BASE_CODE = base64.b64decode('aW1wb3J0IG51bXB5IGFzIG5wCgpkZWYgc2VhcmNoKGN0eCk6CiAgICBsYiA9IG5wLmFzYXJyYXkoY3R4LmxiLCBmbG9hdCk7IHViID0gbnAuYXNhcnJheShjdHgudWIsIGZsb2F0KQogICAgc3BhbiA9IHViIC0gbGIKICAgIHRtID0gbnAuYXNhcnJheShjdHgudHVuaW5nX21hc2ssIGJvb2wpCiAgICBYID0gbnAuYXNhcnJheShjdHgudHJhbnNwbGFudF9hbGwoKSwgZmxvYXQpCiAgICBYID0gbnAuY2xpcChYLCBsYiArIDFlLTYgKiBzcGFuLCB1YiAtIDFlLTYgKiBzcGFuKQogICAgWiA9IG5wLmNsaXAobnAuYXNhcnJheShjdHgudG9feihYKSwgZmxvYXQpLCAtMTQsIDE0KQogICAgWiA9IG5wLm5hbl90b19udW0oWikKICAgICMgb3JkZXIgYnkgZG9ub3IgbG9zcyBpcyB1bmtub3duIGhlcmU7IGtlZXAgYWxsLCBjYXAgYXQgMTAyNCBieSByYW5kb20gc3Vic2V0CiAgICBuID0gWi5zaGFwZVswXQogICAgaWYgbiA+IDEwMjQ6CiAgICAgICAgaWR4ID0gY3R4LnJuZy5jaG9pY2UobiwgMTAyNCwgcmVwbGFjZT1GYWxzZSkKICAgICAgICBaID0gWltpZHhdCiAgICBkZWYgcGFkKEEpOgogICAgICAgIHIgPSAoLUEuc2hhcGVbMF0pICUgNjQKICAgICAgICBpZiByOgogICAgICAgICAgICBBID0gbnAuY29uY2F0ZW5hdGUoW0EsIEFbY3R4LnJuZy5pbnRlZ2VycygwLCBBLnNoYXBlWzBdLCByKV1dLCAwKQogICAgICAgIHJldHVybiBBCiAgICBaID0gcGFkKFopCgogICAgZGVmIGV2KHosIGZpZCk6CiAgICAgICAgaWYgZmlkID49IDUwOgogICAgICAgICAgICBmLCBnID0gY3R4LmV2YWxfeih6KQogICAgICAgIGVsc2U6CiAgICAgICAgICAgIGYsIGcgPSBjdHguZXZhbF96X2xvd2ZpKHosIGZpZCkKICAgICAgICBmID0gbnAubmFuX3RvX251bShucC5hc2FycmF5KGYsIGZsb2F0KSwgbmFuPTFlMywgcG9zaW5mPTFlMywgbmVnaW5mPTFlMykKICAgICAgICBnID0gbnAubmFuX3RvX251bShucC5hc2FycmF5KGcsIGZsb2F0KSkKICAgICAgICByZXR1cm4gZiwgZwoKICAgIGRlZiByYWNlKHosIHN0ZXBzLCBmaWQsIGZyZWV6ZSwgbHIsIG09Tm9uZSwgdj1Ob25lKToKICAgICAgICBpZiBtIGlzIE5vbmU6CiAgICAgICAgICAgIG0gPSBucC56ZXJvc19saWtlKHopOyB2ID0gbnAuemVyb3NfbGlrZSh6KQogICAgICAgIGJlc3QgPSBucC5mdWxsKHouc2hhcGVbMF0sIG5wLmluZikKICAgICAgICBieiA9IHouY29weSgpCiAgICAgICAgZm9yIHMgaW4gcmFuZ2UoMSwgc3RlcHMgKyAxKToKICAgICAgICAgICAgZiwgZyA9IGV2KHosIGZpZCkKICAgICAgICAgICAgaW1wID0gZiA8IGJlc3QKICAgICAgICAgICAgYmVzdCA9IG5wLndoZXJlKGltcCwgZiwgYmVzdCkKICAgICAgICAgICAgYnpbaW1wXSA9IHpbaW1wXQogICAgICAgICAgICBpZiBmcmVlemU6CiAgICAgICAgICAgICAgICBnID0gZy5jb3B5KCk7IGdbOiwgdG1dID0gMC4wCiAgICAgICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgICAgICBzdGVwID0gbHIgKiBkCiAgICAgICAgICAgIGlmIG5vdCBmcmVlemU6CiAgICAgICAgICAgICAgICBzdGVwID0gc3RlcC5jb3B5KCk7IHN0ZXBbOiwgdG1dICo9IDAuMwogICAgICAgICAgICB6ID0gbnAuY2xpcCh6IC0gc3RlcCwgLTE0LCAxNCkKICAgICAgICAgICAgaWYgY3R4LnJlbWFpbmluZygpIDwgMjoKICAgICAgICAgICAgICAgIGJyZWFrCiAgICAgICAgcmV0dXJuIHosIGJlc3QsIGJ6LCBtLCB2CgogICAgZGVmIHRvcCh6LCBzY29yZSwgayk6CiAgICAgICAgbyA9IG5wLmFyZ3NvcnQoc2NvcmUpWzprXQogICAgICAgIHJldHVybiBvCgogICAgdXNlX2xvdyA9IGN0eC5yZW1haW5pbmcoKSA+IDMzMAogICAgRklEID0gMTAKICAgIGlmIHVzZV9sb3c6CiAgICAgICAgdDAgPSBjdHguZWxhcHNlZCgpCiAgICAgICAgIyBmaXJzdCBjYWxsIGJ1aWxkcyB0aGUgbG93LWZpZGVsaXR5IGVuZ2luZQogICAgICAgIGV2KFpbOjY0XSwgRklEKQogICAgICAgIHRfc3dpdGNoID0gY3R4LmVsYXBzZWQoKSArIDAuNSAqIGN0eC5yZW1haW5pbmcoKQogICAgICAgIHBvb2wgPSBaCiAgICAgICAgd2hpbGUgcG9vbC5zaGFwZVswXSA+IDEyOCBhbmQgY3R4LmVsYXBzZWQoKSA8IHRfc3dpdGNoOgogICAgICAgICAgICB6LCBiZXN0LCBieiwgbSwgdiA9IHJhY2UocG9vbCwgNTAsIEZJRCwgVHJ1ZSwgMC4xKQogICAgICAgICAgICBrID0gbWF4KDEyOCwgcG9vbC5zaGFwZVswXSAvLyAyKQogICAgICAgICAgICBvID0gdG9wKHosIGJlc3QsIGspCiAgICAgICAgICAgIHBvb2wgPSB6W29dCiAgICAgICAgICAgIGN0eC5sb2coInJ1bmciLCBwb29sLnNoYXBlWzBdLCBmbG9hdChucC5taW4oYmVzdCkpKQogICAgICAgICMgZXh0cmEgbG93LWZpIHN0ZXBzIG9uIHRoZSAxMjggc3Vydml2b3JzIHVudGlsIHN3aXRjaCB0aW1lCiAgICAgICAgd2hpbGUgY3R4LmVsYXBzZWQoKSA8IHRfc3dpdGNoIC0gMTUgYW5kIHBvb2wuc2hhcGVbMF0gPj0gNjQ6CiAgICAgICAgICAgIHosIGJlc3QsIGJ6LCBtLCB2ID0gcmFjZShwb29sLCA0MCwgRklELCBUcnVlLCAwLjA2KQogICAgICAgICAgICBwb29sID0gegogICAgICAgIHBvb2wgPSBwYWQocG9vbCkKICAgIGVsc2U6CiAgICAgICAgcG9vbCA9IFpbOjI1Nl0KICAgICAgICBwb29sID0gcGFkKHBvb2wpCgogICAgIyBmdWxsIGZpZGVsaXR5OiByZS1yYW5rLCB0aGVuIDY0IHN1cnZpdm9ycwogICAgZiwgXyA9IGV2KHBvb2wsIDUwKQogICAgbyA9IHRvcChwb29sLCBmLCA2NCkKICAgIHBvb2wgPSBwb29sW29dCiAgICBtID0gbnAuemVyb3NfbGlrZShwb29sKTsgdiA9IG5wLnplcm9zX2xpa2UocG9vbCkKICAgIHRzdGFydCA9IGN0eC5lbGFwc2VkKCkKICAgIGR1ciA9IG1heChjdHgucmVtYWluaW5nKCksIDEuMCkKICAgIHMgPSAwCiAgICB3aGlsZSBUcnVlOgogICAgICAgIHMgKz0gMQogICAgICAgIGYsIGcgPSBldihwb29sLCA1MCkKICAgICAgICBmcmFjID0gbWluKChjdHguZWxhcHNlZCgpIC0gdHN0YXJ0KSAvIGR1ciwgMS4wKQogICAgICAgIGxyID0gMC4xMiAqICgxIC0gZnJhYykgKyAwLjAxNQogICAgICAgIG0sIHYsIGQgPSBjdHguYWRhbShtLCB2LCBnLCBzKQogICAgICAgIHN0ZXAgPSBsciAqIGQKICAgICAgICBzdGVwWzosIHRtXSAqPSAwLjMKICAgICAgICBwb29sID0gbnAuY2xpcChwb29sIC0gc3RlcCwgLTE0LCAxNCkK').decode()


def sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * np.asarray(z, float)))


def protect_slot(best, best_z, rows):
    if len(rows) != 4:
        return rows
    unit = sigmoid(best_z)
    protected = rows[:3]
    if np.min(np.sqrt(np.mean((unit[rows[-1]] - unit[protected]) ** 2, axis=1))) >= 0.45:
        return rows

    for candidate in np.argsort(best, kind="stable"):
        merit = best[candidate]
        if not np.isfinite(merit) or merit >= 0 or merit > best[rows[-1]] + 0.10:
            break
        distances = np.sqrt(np.mean((unit[candidate] - unit[protected]) ** 2, axis=1))
        if np.min(distances) >= 0.45:
            print(f"basin-slot: {rows[-1]} -> {candidate}, merit {merit:.6f}", flush=True)
            return [*protected, int(candidate)]
    return rows


def install():
    import algo

    base_commit = algo.commit_rows

    def commit(best, best_z, k, min_u):
        rows = base_commit(best, best_z, k, min_u)
        return protect_slot(best, best_z, rows) if k == 4 else rows

    algo.commit_rows = commit


def main():
    argv = sys.argv[1:]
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
    install()
    hx5_runner.main()


if __name__ == "__main__":
    main()

"""HX4 round controller (pre-registered, docs/research/2026-11-28-hx4-protocol.md)."""
PATIENCE = 2


def incumbent(recs):
    ok = [r for r in recs if r["paired"]["score"] is not None]
    return min(ok, key=lambda r: (r["paired"]["score"], r["round"])) if ok else None


def next_mode(recs):
    """Pre-registered controller: normal (refine the incumbent); after PATIENCE consecutive rounds without a new best,
    one diversify round; after a diversify round that did not become the incumbent, one exploit round on it."""
    if not recs:
        return "normal"
    last, inc = recs[-1], incumbent(recs)
    if last["mode"] == "diversify":
        return "normal" if inc is last else "exploit"
    stale = 0
    for r in reversed(recs):
        if r["mode"] == "diversify" or (inc is not None and r is inc):
            break
        stale += 1
    return "diversify" if stale >= PATIENCE else "normal"

"""Round state and the per-round run quota of an HX6 arm (read from the arm's namespace files only).

A round is open between the parent's `round open` and `round close` rows in `<ns>/_hx6/rounds.jsonl`. Every queue row
the arm adds while a round is open counts against that round: runs with a budget above `smoke_max_budget` are screen
runs, the rest smoke runs. Withdrawn rows still count (the slot was spent on planning, not on GPU, but a withdraw-and-
resubmit loop must not create extra slots).
"""
from . import study as S


def rounds(ns):
    return S.read_jsonl(S.control(ns) / "rounds.jsonl")


def current(ns):
    """(round, opened_utc) of the open round, or None."""
    state = None
    for r in rounds(ns):
        if r["ev"] == "open":
            state = (int(r["round"]), r["t"])
        elif r["ev"] == "close" and state and int(r["round"]) == state[0]:
            state = None
    return state


def last_closed(ns):
    done = [int(r["round"]) for r in rounds(ns) if r["ev"] == "close"]
    return max(done) if done else 0


def window(ns, rnd):
    """(opened, closed or None) of round rnd."""
    op = cl = None
    for r in rounds(ns):
        if int(r["round"]) == rnd:
            if r["ev"] == "open":
                op = r["t"]
            elif r["ev"] == "close":
                cl = r["t"]
    return op, cl


def own_rows(ns):
    return [q for q in S.read_jsonl(ns / "queue.jsonl") if not q["batch"].startswith(S.SEED_PREFIX)]


def replanned(ns):
    """(batch, key) rows the parent withdrew and replanned on another cluster (block 2's move to Leonardo): the
    replacement row carries the slot, so the original does not count a second time."""
    return {(w["batch"], w["key"]) for w in S.read_jsonl(ns / "withdrawn.jsonl") if w.get("replanned_as")}


def rows_in(ns, rnd):
    op, cl = window(ns, rnd)
    if op is None:
        return []
    moved = replanned(ns)
    return [q for q in own_rows(ns) if q["queued_utc"] >= op and (cl is None or q["queued_utc"] <= cl)
            and (q["batch"], q["key"]) not in moved]


def used(ns, rnd):
    rs = rows_in(ns, rnd)
    lim = S.QUOTA["smoke_max_budget"]
    return dict(screen=sum(1 for q in rs if int(q["budget"]) > lim), smoke=sum(1 for q in rs if int(q["budget"]) <= lim))


def check(ns, n_runs, budget):
    """Refuse a submit of n_runs at this budget unless a round is open and the quota has room. Returns the round."""
    cur = current(ns)
    if cur is None:
        raise SystemExit("HX6: no round is open; wait for the next round message before submitting runs")
    rnd = cur[0]
    q, u = S.QUOTA, used(ns, rnd)
    if int(budget) <= q["smoke_max_budget"]:
        left = q["smoke_runs"] - u["smoke"]
        kind = "smoke"
    elif int(budget) == q["screen_budget"]:
        left = q["screen_runs"] - u["screen"]
        kind = "screen"
    else:
        raise SystemExit(f"HX6: budget {budget} s not allowed; screens run at {q['screen_budget']} s (read at 300 s "
                         f"and {q['screen_budget']} s), smoke runs at <= {q['smoke_max_budget']} s")
    if n_runs > left:
        raise SystemExit(f"HX6: round {rnd} {kind} quota: {left} runs left, this submit plans {n_runs}")
    return rnd


def text(ns):
    cur = current(ns)
    if cur is None:
        return f"no round open (last closed: {last_closed(ns)})"
    u, q = used(ns, cur[0]), S.QUOTA
    return (f"round {cur[0]} open since {cur[1]}: screen runs {u['screen']}/{q['screen_runs']} at "
            f"{q['screen_budget']} s, smoke runs {u['smoke']}/{q['smoke_runs']} at <= {q['smoke_max_budget']} s")

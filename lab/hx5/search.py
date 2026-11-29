"""HX5 tree search steps (draft / improve / debug), screen -> confirm, journal, final holdout.
Protocol: docs/research/2026-11-29-hx5-protocol.md.

    .venv/bin/python lab/hx5/search.py null      # reference + same-code null (base twice per stage)
    .venv/bin/python lab/hx5/search.py search    # tree search until a stop rule, then the holdout
"""
import hashlib
import json
import threading
import time

import hx5_orchestrate as O
from hx5_orchestrate import BR, C, FR, SC, TR, D, llm, log

CONFIRMS = []


def failures(n):
    if n.get("status") == "rejected":
        return f"rejected before running: {n.get('check')}"
    return TR.feedback(n, O.ref("screen"), limit=3)


def prompt_for(tree, action, target, nid):
    p = BR.task_text(O.controls()) + "\n\n" + TR.summary(tree) + "\n\n" + TR.journal_text(tree)
    if action == "draft":
        p += BR.STEP["draft"]
    elif action == "improve":
        code = FR.base_code() if target["id"] == 0 else (D / "cands" / f"n{target['id']:02d}.py").read_text()
        why = "the base; no node is confirmed yet" if target["id"] == 0 else \
            f"confirmed, confirm {TR.short(target['confirm']['paired'])}"
        p += BR.STEP["improve"].format(nid=f"n{target['id']:02d}", why=why, code=code)
        if target["id"] and target.get("screen"):
            p += "\nIts screen runs:\n" + TR.feedback(target, O.ref("screen"))
    else:
        code = (D / "cands" / f"n{target['id']:02d}.py").read_text() if (D / "cands" / f"n{target['id']:02d}.py").exists() \
            else target.get("code", "")
        p += BR.STEP["debug"].format(nid=f"n{target['id']:02d}", code=code, fail=failures(target))
    return p + f"\n\nWrite node n{nid:02d}."


def notes(n, result, fb):
    try:
        w = llm.call(BR.NOTES.format(nid=f"n{n['id']:02d}", action=n["action"], parent=f"n{n['parent']:02d}",
                                     title=n.get("title"), mech=n.get("mechanism"), result=result, feedback=fb[-6000:]),
                     O.WORKER, BR.NOTES_SYSTEM, f"notes:n{n['id']:02d}")
        return w["text"].strip()
    except Exception as e:  # noqa: BLE001
        return f"(journal call failed: {str(e)[:120]}) {result}"


def confirm(tree, n):
    v, i = O.run_batch(f"n{n['id']:02d}-confirm", n["cand"], "confirm")
    p = SC.paired(v, O.ref("confirm"))
    with O.TREE_LOCK:
        inc = tree.incumbent()
        inc_score = None if inc["id"] == 0 else inc["confirm"]["paired"]["score"]
        ok = SC.accepted(p, O.nullp("confirm"), inc_score)
        n["confirm"] = dict(values=v, info=i, paired=p, incumbent_at_decision=inc["id"], accepted=ok)
        n["status"] = "confirmed" if ok else "confirm-fail"
        tree.save(n)
        text = f"confirm {SC.fmt(p)} vs same-code {TR.short(O.nullp('confirm'))}: " + \
            ("ACCEPTED, new incumbent" if ok else "not accepted")
        tree.journal(dict(node=n["id"], kind="confirm", text=text, t=time.time()))
    log(f"n{n['id']:02d} confirm: {SC.fmt(p)} -> {'CONFIRMED' if ok else 'not accepted'}")


def step(tree, slot):
    with O.TREE_LOCK:
        if TR.stop_reason(tree, llm.spent(), O.USD_STOP):
            return False
        action, target = TR.choose(tree, slot)
        nid = max(tree.nodes) + 1
        n = dict(id=nid, slot=slot, action=action, parent=target["id"], status="proposing",
                 debug_depth=target.get("debug_depth", 0) + 1 if action == "debug" else 0, t0=time.time())
        tree.save(n)
    prompt = prompt_for(tree, action, target, nid)
    (D / "cands" / f"n{nid:02d}.prompt.txt").write_text(prompt)
    w = llm.call(prompt, O.WORKER, O.SYSTEM, f"worker:n{nid:02d}")
    title, mech, code = BR.parse(w["text"])
    (D / "cands" / f"n{nid:02d}.response.txt").write_text(w["text"])
    n.update(title=title, mechanism=mech, worker_cost=w["cost"], code_sha256=FR.sha(code or ""),
             prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(), check=FR.check(code))
    if n["check"]:
        (D / "cands" / f"n{nid:02d}.py").write_text(code or "")
        n["status"] = "rejected"
        with O.TREE_LOCK:
            tree.save(n)
            tree.journal(dict(node=nid, kind="check", text=f"{title}: rejected before running ({n['check']})",
                              t=time.time()))
        log(f"n{nid:02d} {action} <- n{target['id']:02d}: {title[:60]} -> rejected: {n['check'][:80]}")
        return True
    n["cand"] = O.stage_cand(f"n{nid:02d}", code)
    n["status"] = "screening"
    with O.TREE_LOCK:
        tree.save(n)
    log(f"n{nid:02d} {action} <- n{target['id']:02d}: {title[:70]} (screening)")
    screen(tree, n)
    return True


def screen(tree, n):
    nid, title = n["id"], n.get("title") or ""
    v, i = O.run_batch(f"n{nid:02d}-screen", n["cand"], "screen")
    p = SC.paired(v, O.ref("screen"))
    n["screen"] = dict(values=v, info=i, paired=p)
    gate = SC.gate(p, O.nullp("screen"))
    n["status"] = "buggy" if p["score"] is None else ("confirm-pending" if gate else "screen-fail")
    result = f"screen {SC.fmt(p)} vs same-code {TR.short(O.nullp('screen'))} -> {n['status']}"
    n["notes"] = notes(n, result, TR.feedback(n, O.ref("screen"), limit=2))
    with O.TREE_LOCK:
        tree.save(n)
        tree.journal(dict(node=nid, kind="screen", text=f"{title}: {result}. {n['notes']}", t=time.time()))
    log(f"n{nid:02d} screen: {SC.fmt(p)} -> {n['status']} | USD {llm.spent():.2f}")
    if gate:
        th = threading.Thread(target=confirm, args=(tree, n))
        th.start()
        CONFIRMS.append(th)


def slot_loop(tree, slot):
    while True:
        try:
            if not step(tree, slot):
                return
        except llm.BudgetExceeded:
            return
        except Exception as e:  # noqa: BLE001  a broken step is logged; the slot continues with the next one
            log(f"slot {slot} step error: {str(e)[:400]}")
            time.sleep(120)


def holdout(tree):
    inc = tree.incumbent()
    if inc["id"] == 0:
        log("no confirmed incumbent: holdout not run (fresh set 4 stays unused)")
        return None
    out = {}

    def go(arm, rel):
        out[arm] = O.run_batch(f"holdout-{arm}", rel, "holdout")
    ths = [threading.Thread(target=go, args=("base", "cands/base.py")),
           threading.Thread(target=go, args=(f"n{inc['id']:02d}", inc["cand"]))]
    [t.start() for t in ths]
    [t.join() for t in ths]
    p = SC.paired(out[f"n{inc['id']:02d}"][0], out["base"][0])
    rec = dict(incumbent=inc["id"], paired=p, base=out["base"][0], cand=out[f"n{inc['id']:02d}"][0])
    (D / "holdout.json").write_text(json.dumps(rec, indent=1, default=str))
    log(f"holdout n{inc['id']:02d} - base (fresh set 4, 10 x 2, 1800 s): {SC.fmt(p)}")
    return rec


def search():
    tree = TR.Tree(D)
    if 0 not in tree.nodes:
        tree.save(dict(id=0, action="root", parent=0, status="incumbent", title="BASE: global40 racing (steered-r14)",
                       cand="cands/base.py", code_sha256=FR.STEERED_SHA))
    for n in tree.children():  # resume: drop never-run proposals, finish unfinished screens/confirms
        if n.get("status") == "proposing":
            (D / "tree" / f"n{n['id']:02d}.json").unlink()
            tree.nodes.pop(n["id"])
        elif n.get("status") == "screening":
            th = threading.Thread(target=screen, args=(tree, n))
            th.start()
            CONFIRMS.append(th)
        elif n.get("status") == "confirm-pending":
            th = threading.Thread(target=confirm, args=(tree, n))
            th.start()
            CONFIRMS.append(th)
    ths = [threading.Thread(target=slot_loop, args=(tree, s)) for s in range(SLOTS)]
    [t.start() for t in ths]
    [t.join() for t in ths]
    log("search stopped:", TR.stop_reason(tree, llm.spent(), O.USD_STOP), "| waiting for",
        sum(t.is_alive() for t in CONFIRMS), "confirm stage(s)")
    [t.join() for t in CONFIRMS]
    log("search done; incumbent", f"n{tree.incumbent()['id']:02d}", "| GPU", f"{C.ledger():.1f}", "A100-h | USD",
        f"{llm.spent():.2f}")
    holdout(tree)
    log("GPU total", f"{C.ledger():.1f}", "A100-h")


if __name__ == "__main__":
    import sys
    if sys.argv[1] == "search":  # owner decision, November 29: research moves to general agent harnesses (lab/agentkit)
        log("scripted tree search not run (owner decision, November 29); HX5 ends after the null calibration")
        sys.exit(0)
    O.PUMP = O.Pump()
    O.PUMP.start()
    {"null": O.null, "search": search}[sys.argv[1]]()

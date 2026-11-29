"""HX5 solution tree and journal (pre-registered expansion policy, docs/research/2026-11-29-hx5-protocol.md).

Node 0 is the root: global40's racing module (BASE), the incumbent until a node is confirmed. Each node is stored as
data/hx5-20261129/tree/nNN.json; the journal is journal.jsonl. Status: checking -> rejected (sandbox check) |
screening -> buggy (no screen score) | screen-fail | confirm-pending -> confirm-fail | confirmed.
"""
import json
from pathlib import Path

N_DRAFT, MAX_DEBUG, STALE, MAX_NODES, STOP_AFTER = 3, 3, 4, 20, 8
DECIDED = ("rejected", "buggy", "screen-fail", "confirm-fail", "confirmed")


class Tree:
    def __init__(self, root_dir):
        self.dir = Path(root_dir)
        (self.dir / "tree").mkdir(parents=True, exist_ok=True)
        self.nodes = {int(p.stem[1:]): json.loads(p.read_text()) for p in sorted((self.dir / "tree").glob("n*.json"))}

    def save(self, n):
        self.nodes[n["id"]] = n
        (self.dir / "tree" / f"n{n['id']:02d}.json").write_text(json.dumps(n, indent=1, default=str))

    def children(self):
        return [self.nodes[k] for k in sorted(self.nodes) if k > 0]

    def incumbent(self):
        """Best confirmed node by confirm score (ties: earlier); the root when none."""
        ok = [n for n in self.children() if n.get("status") == "confirmed"]
        return min(ok, key=lambda n: (n["confirm"]["paired"]["score"], n["id"])) if ok else self.nodes[0]

    def journal(self, entry):
        with open(self.dir / "journal.jsonl", "a") as fh:
            fh.write(json.dumps(entry) + "\n")

    def journal_entries(self):
        p = self.dir / "journal.jsonl"
        return [json.loads(l) for l in p.read_text().splitlines() if l.strip()] if p.exists() else []


def choose(tree, slot):
    """(action, target node) for the next node of `slot`: debug the slot's last node if it has no score (depth < 3);
    else draft until 3 drafts exist, or when 4 improve nodes since the last draft or confirmation produced no
    confirmed node; else improve the incumbent."""
    ch = tree.children()
    mine = [n for n in ch if n.get("slot") == slot]
    if mine and mine[-1].get("status") in ("rejected", "buggy") and mine[-1].get("debug_depth", 0) < MAX_DEBUG:
        return "debug", mine[-1]
    if sum(n["action"] == "draft" for n in ch) < N_DRAFT:
        return "draft", tree.nodes[0]
    stale = 0
    for n in reversed(ch):
        if n["action"] == "draft" or n.get("status") == "confirmed":
            break
        stale += n["action"] == "improve"
    if stale >= STALE:
        return "draft", tree.nodes[0]
    return "improve", tree.incumbent()


def stop_reason(tree, usd, usd_cap):
    ch = tree.children()
    if len(ch) >= MAX_NODES:
        return f"{MAX_NODES} nodes"
    if usd > usd_cap:
        return f"model calls at {usd:.2f} USD"
    run = 0
    for n in reversed(ch):
        if n.get("status") == "confirmed":
            break
        run += 1
    tail = ch[len(ch) - run:]
    k = 0
    for n in tail:  # oldest first: consecutive decided, non-confirmed nodes after the last confirmation
        if n.get("status") not in DECIDED:
            break
        k += 1
    return f"{STOP_AFTER} consecutive nodes without a confirmed incumbent" if k >= STOP_AFTER else None


def short(p):
    if not p or p.get("score") is None:
        return "no score"
    lo, hi = p["ci"]
    return f"{p['score']:+.3f} [{lo:+.3f},{hi:+.3f}] {p['deeper']}/{p['n_topologies']}"


def summary(tree):
    lines = ["Solution tree (node, parent, action, status, screen vs BASE [CI] deeper, confirm, title):",
             "- n00 root BASE (global40's racing) incumbent until a node is confirmed"]
    for n in tree.children():
        conf = short((n.get("confirm") or {}).get("paired")) if n.get("confirm") else "-"
        lines.append(f"- n{n['id']:02d} <- n{n['parent']:02d} {n['action']:7s} {n.get('status', '?'):15s} "
                     f"screen {short((n.get('screen') or {}).get('paired'))}; confirm {conf}; {n.get('title', '')[:80]}")
    inc = tree.incumbent()
    lines.append(f"Incumbent: n{inc['id']:02d}.")
    return "\n".join(lines)


def journal_text(tree, last=24):
    es = tree.journal_entries()[-last:]
    return "Journal (what was tried and learned, oldest first):\n" + (
        "\n".join(f"- n{e['node']:02d} [{e['kind']}] {e['text']}" for e in es) if es else "- (empty)")


def feedback(n, ref, limit=2):
    """Per-run lines for a node's screen; failure details for up to `limit` failing runs."""
    out, shown = [], 0
    for k, info in (n.get("screen") or {}).get("info", {}).items():
        v, r = info.get("value"), ref.get(k)
        f = lambda x: "none" if x is None else f"{x:+.3f}"  # noqa: E731
        out.append(f"- {k}: {info.get('status')}, yours {f(v)} vs BASE {f(r)}; racing {info.get('race_status')} "
                   f"best {f(info.get('race_best'))}, hand-over top {[round(x, 3) for x in info.get('handoff_top4') or []]}"
                   f" distinct {info.get('n_distinct')}, commit at {info.get('commit_prog')}, prepare "
                   f"{info.get('prepare_s')} s")
        if v is None and shown < limit:
            shown += 1
            out.append("  failure: " + (info.get("prepare_error") or info.get("err_tail") or "no output")[-1800:])
    return "\n".join(out)

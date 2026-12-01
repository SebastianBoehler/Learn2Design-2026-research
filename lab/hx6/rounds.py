"""Round control for the parent: open (quota on, brief/skill snapshot, round message), check (is the round finished?),
probe message, close (archive copy, scores, transcript measures, probe score, round record).
"""
import gzip
import hashlib
import json
import shutil
from pathlib import Path

from . import briefs as BR
from . import metrics as M
from . import probes as PR
from . import quota as Q
from . import study as S
from . import transcript as T


def _ns(arm):
    return S.namespace(arm)


def snapshot(arm, rnd):
    """Archive the arm's brief and skill as they are at a round boundary; returns their hashes."""
    wt, dst = S.worktree(arm), S.control(_ns(arm)) / "brief-history" / f"r{rnd:02d}"
    dst.mkdir(parents=True, exist_ok=True)
    out = {}
    for rel in ("HX6-BRIEF.md", *sorted(str(p.relative_to(wt)) for p in (wt / ".claude/skills").rglob("*")
                                         if p.is_file())):
        b = (wt / rel).read_bytes()
        out[rel] = hashlib.sha256(b).hexdigest()
        (dst / rel.replace("/", "__")).write_bytes(b)
    return out


def open_round(arm):
    ns = _ns(arm)
    if Q.current(ns):
        raise SystemExit(f"{arm}: round {Q.current(ns)[0]} is still open")
    rnd = Q.last_closed(ns) + 1
    if rnd > S.CFG["rounds"]:
        raise SystemExit(f"{arm}: all {S.CFG['rounds']} rounds are done")
    snap = snapshot(arm, rnd)
    prev = S.read_jsonl(S.control(ns) / "rounds.jsonl")
    last = next((r["files"] for r in reversed(prev) if r["ev"] == "open"), None)
    changed = sorted(k for k in set(snap) | set(last or {}) if (last or {}).get(k) != snap.get(k)) if last else []
    S.append_jsonl(S.control(ns) / "rounds.jsonl", dict(ev="open", round=rnd, t=S.now(), files=snap,
                                                         changed_since_last=changed))
    if changed and not S.arm(arm)["self_edit"]:
        print(f"WARNING {arm}: brief/skill changed outside a self-edit arm: {changed}")
    return rnd, BR.round_message(arm, rnd)


def check(arm):
    """Reasons the open round is not finished (empty list: finished)."""
    ns = _ns(arm)
    cur = Q.current(ns)
    if not cur:
        return ["no round is open"]
    rows = Q.rows_in(ns, cur[0])
    sent = {(r["batch"], r["key"]) for r in S.read_jsonl(ns / "runs.jsonl")}
    why = []
    waiting = [r for r in rows if (r["batch"], r["key"]) not in sent]
    withdrawn = {(r["batch"], r["key"]) for r in S.read_jsonl(ns / "withdrawn.jsonl")}
    waiting = [r for r in waiting if (r["batch"], r["key"]) not in withdrawn]
    if waiting:
        why.append(f"{len(waiting)} runs still in the local queue")
    unpulled = [f"{r['batch']}/{r['key']}" for r in rows if (r["batch"], r["key"]) in sent
                and not M.key_done(ns, r["batch"], r["key"])]
    if unpulled:
        why.append(f"{len(unpulled)} submitted runs not finished or not pulled (lab run status / lab run pull)")
    return why


def probe(arm):
    cur = Q.current(_ns(arm))
    if not cur:
        raise SystemExit(f"{arm}: no round open")
    return PR.message(arm, cur[0])


def _gz(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    with open(src, "rb") as a, gzip.open(dst, "wb") as b:
        shutil.copyfileobj(a, b)


def close(arm, transcripts=None, force=False):
    """Close the open round and write archive/<arm>/rounds/rNN.json."""
    ns = _ns(arm)
    cur = Q.current(ns)
    if not cur:
        raise SystemExit(f"{arm}: no round open")
    rnd, opened = cur
    why = check(arm)
    if why and not force:
        raise SystemExit(f"{arm} round {rnd} not finished: {'; '.join(why)} (use --force to close anyway, logged)")
    S.append_jsonl(S.control(ns) / "rounds.jsonl", dict(ev="close", round=rnd, t=S.now(), forced=bool(why),
                                                         unfinished=why))
    lab = M.sync(arm)
    cfg = json.loads((S.control(lab) / "project.json").read_text())  # archive copy: no cluster room at all
    cfg["galvani"]["lab_max_inflight"] = 0
    for v in cfg.get("clusters", {}).values():
        if isinstance(v, dict) and "lab_max_inflight" in v:
            v["lab_max_inflight"] = 0
    (S.control(lab) / "project.json").write_text(json.dumps(cfg, indent=1))
    scores = M.batch_scores(arm, lab, sorted(M.screens(lab)))
    files = [Path(t) for t in transcripts] if transcripts else T.sessions(S.worktree(arm), since=opened)
    parsed = [T.parse(f) for f in files]
    win = [T.window(p, opened) for p in parsed]
    probe_t = None
    probe_res = dict(found=False)
    for p in parsed:
        hits = [x["t"] for x in p["prompts"] if PR.marker(arm, rnd) in x["text"]]
        if hits:
            probe_t = hits[-1]
            probe_res = PR.from_transcript(p, arm, rnd, M.truth(lab, scores, probe_t, S.primary_at(arm)),
                                           exclude=S.setting(arm, "probe_exclude", []))
    others = [str(S.worktree(n)) for n in S.ARMS if n != arm]
    forbid = [str(S.ROOT), *others, "lab.agentkit", "LAB_DATA=", "LAB_CONFIG=", "git ", "ssh ", "sbatch", "scancel"]
    bad_tools = {"Agent", "Task", "mcp__t3-code__delegate_task", "mcp__t3-code__t3_thread_launch"}
    audit = [x for p in win for x in T.audit(p, forbid)]
    audit += [dict(t=x["t"], name=x["name"], fragment="tool") for p in win for x in p["tools"] if x["name"] in bad_tools]
    for f in files:
        _gz(f, S.archive(arm) / "transcripts" / f"r{rnd:02d}-{f.name}.gz")
    rec = M.round_record(arm, rnd, lab, scores)
    rec.update(transcripts=[str(f) for f in files], context=[T.summary(p) for p in win],
               context_by_call=[dict(file=Path(p["file"]).name, calls=[{k: c[k] for k in ("t", "context", "epoch",
                                                                                         "age_calls")}
                                                                      for c in p["calls"]]) for p in win],
               subagents=[s for p in win for s in p["subagents"]], probe=probe_res, probe_t=probe_t, audit=audit,
               bash_lab_calls=sum(1 for p in win for c in T.bash_commands(p) if "lab " in c["command"]))
    out = S.archive(arm) / "rounds" / f"r{rnd:02d}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=1, default=str))
    return out, rec

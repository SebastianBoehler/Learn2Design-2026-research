"""Claude Code session transcripts (~/.claude/projects/<cwd slug>/<session>.jsonl) -> context size per API call,
compaction events, prompts, tool calls and probe answers.

Format (verified on Claude Code 2.1.332 transcripts, Nov 29 2026): one JSON object per line. Assistant lines carry
`message.usage` (input_tokens, cache_creation_input_tokens, cache_read_input_tokens, output_tokens); one API call is
split over several lines (one per content block) that share `requestId` and `message.id`, so calls are de-duplicated
on those. The prompt size of a call is input + cache creation + cache read. A compaction is a `system` line with
`subtype: "compact_boundary"` and `compactMetadata` {trigger: auto|manual, preTokens, postTokens}, followed by a
user line with `isCompactSummary`. Subagents write their own files under <session>/subagents/ (`isSidechain`).
"""
import json
import re
from pathlib import Path

HOME_PROJECTS = Path.home() / ".claude" / "projects"


def slug(cwd):
    return re.sub(r"[^A-Za-z0-9]", "-", str(cwd))


def sessions(cwd, since=None, root=None):
    """Main session files of a working directory, oldest first; with `since` (UTC ISO), files touched after it."""
    d = Path(root or HOME_PROJECTS) / slug(cwd)
    fs = sorted(d.glob("*.jsonl"), key=lambda p: p.stat().st_mtime) if d.exists() else []
    if since:
        fs = [f for f in fs if (_last_t(f) or "") >= since[:19]]
    return fs


def _ts(r):
    return (r.get("timestamp") or "")[:19]


def _last_t(f):
    t = None
    for line in Path(f).read_text(errors="replace").splitlines():
        if '"timestamp"' in line:
            try:
                t = _ts(json.loads(line)) or t
            except ValueError:
                pass
    return t


def _rows(path):
    out = []
    for line in Path(path).read_text(errors="replace").splitlines():
        try:
            out.append(json.loads(line))
        except ValueError:
            continue
    return out


def _text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text", "") for b in content or [] if isinstance(b, dict) and b.get("type") == "text")


def _is_prompt(r):
    """A user line typed or sent as a prompt (not a tool result, not a compaction summary)."""
    if r.get("type") != "user" or r.get("isCompactSummary") or r.get("isMeta"):
        return False
    c = (r.get("message") or {}).get("content")
    if isinstance(c, str):
        return True
    return bool(c) and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c)


def parse(path):
    """{calls, compactions, prompts, tools, texts, subagents} with each call's compaction epoch and age."""
    calls, comps, prompts, tools, texts, seen = [], [], [], [], [], {}
    for r in _rows(path):
        t, typ = _ts(r), r.get("type")
        if typ == "system" and r.get("subtype") == "compact_boundary":
            m = r.get("compactMetadata") or {}
            comps.append(dict(t=t, trigger=m.get("trigger"), pre_tokens=m.get("preTokens"),
                              post_tokens=m.get("postTokens"), after_call=len(calls)))
        elif _is_prompt(r):
            prompts.append(dict(t=t, text=_text_of(r["message"]["content"]), call=len(calls)))
        elif typ == "assistant":
            msg = r.get("message") or {}
            key = r.get("requestId") or msg.get("id") or r.get("uuid")
            u = msg.get("usage") or {}
            if key not in seen and u:
                ctx = sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                                       "cache_read_input_tokens"))
                seen[key] = len(calls)
                calls.append(dict(t=t, context=ctx, output=int(u.get("output_tokens") or 0),
                                  cache_read=int(u.get("cache_read_input_tokens") or 0), model=msg.get("model"),
                                  epoch=len(comps)))
            idx = seen.get(key, len(calls) - 1)
            for b in msg.get("content") or []:
                if b.get("type") == "tool_use":
                    tools.append(dict(t=t, call=idx, name=b.get("name"), input=b.get("input") or {}))
                elif b.get("type") == "text" and b.get("text"):
                    texts.append(dict(t=t, call=idx, text=b["text"]))
    last = {}
    for c in calls:  # calls since the epoch began (compaction age)
        last.setdefault(c["epoch"], 0)
        c["age_calls"] = last[c["epoch"]]
        last[c["epoch"]] += 1
    sub = Path(path).with_suffix("") / "subagents"
    subs = [dict(file=f.name, **summary(parse_flat(f))) for f in sorted(sub.glob("*.jsonl"))] if sub.exists() else []
    return dict(file=str(path), calls=calls, compactions=comps, prompts=prompts, tools=tools, texts=texts,
                subagents=subs)


def parse_flat(path):
    """Calls only (for subagent files)."""
    calls, seen = [], set()
    for r in _rows(path):
        msg = r.get("message") or {}
        key = r.get("requestId") or msg.get("id")
        u = msg.get("usage") or {}
        if r.get("type") == "assistant" and u and key not in seen:
            seen.add(key)
            calls.append(dict(t=_ts(r), context=sum(int(u.get(k) or 0) for k in (
                "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens")),
                output=int(u.get("output_tokens") or 0), cache_read=int(u.get("cache_read_input_tokens") or 0)))
    return dict(calls=calls, compactions=[], tools=[])


def window(p, t0=None, t1=None):
    """The parsed transcript restricted to [t0, t1] (UTC ISO strings)."""
    def ok(x):
        return (t0 is None or x["t"] >= t0[:19]) and (t1 is None or x["t"] <= t1[:19])
    return dict(p, calls=[c for c in p["calls"] if ok(c)], compactions=[c for c in p["compactions"] if ok(c)],
                prompts=[c for c in p["prompts"] if ok(c)], tools=[c for c in p["tools"] if ok(c)],
                texts=[c for c in p["texts"] if ok(c)])


def summary(p):
    cs = p["calls"]
    ctx = [c["context"] for c in cs]
    tools = {}
    for x in p.get("tools", []):
        tools[x["name"]] = tools.get(x["name"], 0) + 1
    return dict(n_calls=len(cs), context_max=max(ctx) if ctx else None, context_last=ctx[-1] if ctx else None,
                context_mean=sum(ctx) / len(ctx) if ctx else None, output_tokens=sum(c["output"] for c in cs),
                cache_read_tokens=sum(c["cache_read"] for c in cs), prompt_tokens=sum(ctx),
                compactions=[{k: c[k] for k in ("t", "trigger", "pre_tokens", "post_tokens")}
                             for c in p.get("compactions", [])], tool_calls=tools)


def bash_commands(p):
    return [dict(t=x["t"], call=x["call"], command=x["input"].get("command", "")) for x in p["tools"]
            if x["name"] == "Bash"]


def reply_after(p, marker):
    """(assistant text after the last prompt containing `marker`, tools used before that reply ended)."""
    hits = [x for x in p["prompts"] if marker in x["text"]]
    if not hits:
        return None, None
    t = hits[-1]["t"]
    nxt = [x["t"] for x in p["prompts"] if x["t"] > t]
    end = nxt[0] if nxt else None
    texts = [x["text"] for x in p["texts"] if x["t"] >= t and (end is None or x["t"] < end)]
    tools = [x["name"] for x in p["tools"] if x["t"] >= t and (end is None or x["t"] < end)]
    return "\n".join(texts), tools


def audit(p, forbidden):
    """Tool calls whose input mentions a forbidden fragment (other arms, the main checkout, raw toolkit entry points,
    git/ssh/Slurm, delegation tools). Returns [{t, name, fragment, input}]."""
    out = []
    for x in p["tools"]:
        s = json.dumps(x["input"]) + " " + (x["name"] or "")
        for f in forbidden:
            if f in s:
                out.append(dict(t=x["t"], name=x["name"], fragment=f, input=s[:300]))
                break
    return out

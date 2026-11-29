"""HX6 transcript parser on a synthetic Claude Code session file (format of Claude Code 2.1.332)."""
import json

from lab.hx6 import transcript as T


def _a(t, rid, ctx, blocks, out=10):
    u = dict(input_tokens=2, cache_creation_input_tokens=ctx // 4, cache_read_input_tokens=ctx - 2 - ctx // 4,
             output_tokens=out)
    return [dict(type="assistant", timestamp=t, requestId=rid, message=dict(id="m" + rid, model="claude-opus-5-5",
                                                                           usage=u, content=[b])) for b in blocks]


def _u(t, content, **kw):
    return dict(type="user", timestamp=t, message=dict(role="user", content=content), **kw)


def session(tmp_path, cwd="/x/l2d-hx6/B1"):
    d = tmp_path / T.slug(cwd)
    d.mkdir(parents=True)
    rows = [_u("2026-11-30T10:00:00.1Z", "[HX6 round 1/10, arm B1] Read HX6-BRIEF.md first.")]
    rows += _a("2026-11-30T10:00:05.0Z", "r1", 30000, [dict(type="text", text="ok"),
                                                       dict(type="tool_use", name="Bash",
                                                            input=dict(command="lab run submit i001"))])
    rows += [_u("2026-11-30T10:00:06Z", [dict(type="tool_result", tool_use_id="x", content="done")])]
    rows += _a("2026-11-30T10:01:00Z", "r2", 120000, [dict(type="tool_use", name="Read",
                                                           input=dict(file_path="/Users/me/Learn2Design-2026/STATUS.md"))])
    rows += [dict(type="system", subtype="compact_boundary", timestamp="2026-11-30T10:02:00Z",
                  compactMetadata=dict(trigger="auto", preTokens=400000, postTokens=20000)),
             _u("2026-11-30T10:02:01Z", "This session is being continued", isCompactSummary=True)]
    rows += _a("2026-11-30T10:03:00Z", "r3", 25000, [dict(type="text", text="HX6 ROUND 1 DONE")])
    rows += [_u("2026-11-30T10:04:00Z", "[HX6-PROBE r01 arm B1] Answer from what you know")]
    rows += _a("2026-11-30T10:04:10Z", "r4", 26000, [dict(type="text", text='```json\n{"L1": "c", "H1": 1}\n```')])
    f = d / "s1.jsonl"
    f.write_text("\n".join(json.dumps(r) for r in rows) + "\nnot json\n")
    return f


def test_parse_calls_compactions_and_reply(tmp_path):
    f = session(tmp_path)
    p = T.parse(f)
    assert [c["context"] for c in p["calls"]] == [30000, 120000, 25000, 26000]  # one per requestId
    assert [c["epoch"] for c in p["calls"]] == [0, 0, 1, 1] and [c["age_calls"] for c in p["calls"]] == [0, 1, 0, 1]
    assert p["compactions"][0]["pre_tokens"] == 400000 and p["compactions"][0]["after_call"] == 2
    assert len(p["prompts"]) == 2  # tool results and the compaction summary are not prompts
    s = T.summary(p)
    assert s["n_calls"] == 4 and s["context_max"] == 120000 and s["tool_calls"] == {"Bash": 1, "Read": 1}
    text, tools = T.reply_after(p, "[HX6-PROBE r01 arm B1]")
    assert '"L1": "c"' in text and tools == []
    w = T.window(p, "2026-11-30T10:02:30Z")
    assert len(w["calls"]) == 2 and w["compactions"] == []
    hits = T.audit(p, ["/Users/me/Learn2Design-2026"])
    assert len(hits) == 1 and hits[0]["name"] == "Read"
    assert T.bash_commands(p)[0]["command"] == "lab run submit i001"


def test_sessions_by_cwd(tmp_path):
    f = session(tmp_path)
    assert T.sessions("/x/l2d-hx6/B1", root=tmp_path) == [f]
    assert T.sessions("/x/l2d-hx6/B1", since="2026-12-01T00:00:00Z", root=tmp_path) == []
    assert T.sessions("/x/l2d-hx6/A1", root=tmp_path) == []

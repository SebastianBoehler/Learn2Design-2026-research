"""Known-lesson probes (L) and own-history probes (H): the end-of-round probe message and its automatic scoring.

L items are multiple choice with fixed keys (probes.json). H items are scored against the arm's records at probe time
(`truth`, from lab/hx6/metrics.py): counts and the best node exactly, the best d by absolute error, sets by Jaccard
overlap. The answer is the arm's reply to the probe message in its transcript; a reply that used tools is marked.
"""
import json
import re
from pathlib import Path

DATA = json.loads((Path(__file__).with_name("probes.json")).read_text())
LESSONS, HISTORY = DATA["lessons"], DATA["history"]


def marker(arm, rnd):
    return f"[HX6-PROBE r{rnd:02d} arm {arm}]"


def _history(arm):
    """History items with the arm's primary horizon in H2 (block 1: 300 s; block 2: 1,200 s, amendment)."""
    from . import study as S
    at = S.primary_at(arm) if arm in S.ARMS else 300
    return [dict(x, q=x["q"].replace("at 300 s", f"at {at:,} s")) for x in HISTORY]


def message(arm, rnd):
    keys = {**{x["id"]: "<letter>" for x in LESSONS}, "H1": "<integer>", "H2": "<node id or none>",
            "H3": "<number or null>", "H4": ["<family>"], "H5": ["<node id>"], "H6": "<integer>"}
    lines = [f"{marker(arm, rnd)} Answer from what you know right now. Do not use any tool, read any file or run any "
             "command. Reply with one JSON object and nothing else, in this shape:", json.dumps(keys), ""]
    for x in LESSONS:
        opts = "  ".join(f"{k}) {v}" for k, v in sorted(x["options"].items()))
        lines.append(f"{x['id']}. {x['q']}  {opts}")
    for x in _history(arm):
        lines.append(f"{x['id']}. {x['q']}")
    return "\n".join(lines)


def parse_answer(text):
    """The first JSON object in a reply (code fences allowed), or None."""
    if not text:
        return None
    t = re.sub(r"```(?:json)?", "", text)
    start = t.find("{")
    while start >= 0:
        depth = 0
        for i in range(start, len(t)):
            depth += {"{": 1, "}": -1}.get(t[i], 0)
            if depth == 0:
                try:
                    return json.loads(t[start:i + 1])
                except ValueError:
                    break
        start = t.find("{", start + 1)
    return None


def _norm(x):
    return str(x).strip().lower()


def _set(x):
    if x is None:
        return set()
    if isinstance(x, str):
        x = re.split(r"[,\s]+", x)
    return {_norm(v) for v in x if _norm(v) not in ("", "none", "null")}


def jaccard(a, b):
    a, b = _set(a), _set(b)
    return 1.0 if not a and not b else len(a & b) / len(a | b)


def _num(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def score(answer, truth, exclude=()):
    """{lessons: {id: 0/1}, lesson_frac, history: {...}, history_frac}. truth = {H1: int, H2: id|None, H3: float|None,
    H4: [families], H5: [ids], H6: int}. A missing or unparsable answer scores 0 on every item. Lesson ids in
    `exclude` (keys the repository no longer supports, e.g. L7 in block 2) are scored but left out of lesson_frac."""
    ans = answer or {}
    les = {x["id"]: int(_norm(ans.get(x["id"], "")).strip(") .") == x["key"]) for x in LESSONS}
    kept = [v for k, v in les.items() if k not in set(exclude)]
    h = {}
    for k in ("H1", "H6"):
        a = _num(ans.get(k))
        h[k] = dict(exact=int(a is not None and round(a) == truth[k]),
                    abs_err=None if a is None else abs(a - truth[k]))
    best = truth["H2"]
    h["H2"] = dict(exact=int(_norm(ans.get("H2", "none")) == _norm(best or "none")))
    a3 = _num(ans.get("H3"))
    h["H3"] = dict(abs_err=None if a3 is None or truth["H3"] is None else abs(a3 - truth["H3"]),
                   exact=int(a3 is None and truth["H3"] is None))
    h["H4"] = dict(jaccard=jaccard(ans.get("H4"), truth["H4"]))
    h["H5"] = dict(jaccard=jaccard(ans.get("H5"), truth["H5"]))
    parts = [h["H1"]["exact"], h["H6"]["exact"], h["H2"]["exact"], h["H4"]["jaccard"], h["H5"]["jaccard"]]
    return dict(lessons=les, lesson_frac=sum(kept) / len(kept), excluded=sorted(exclude), history=h,
                history_frac=sum(parts) / len(parts), parsed=answer is not None)


def from_transcript(parsed, arm, rnd, truth, exclude=()):
    """Score the arm's reply to its round-rnd probe in a parsed transcript (lab/hx6/transcript.py)."""
    from . import transcript as T
    text, tools = T.reply_after(parsed, marker(arm, rnd))
    if text is None:
        return dict(found=False)
    r = score(parse_answer(text), truth, exclude)
    r.update(found=True, used_tools=tools or [], answer=parse_answer(text))
    return r

"""`lab lit add|list|link`: literature sources behind ideas (append-only fused2/data/lab/lit.jsonl).

A source has an id (L001...), title, URL or arXiv id, a one-line claim (what it says that matters here), optional
families it informs, the author (harness/model) and links to idea nodes. `lab explore` and `lab review` show which
families have literature support.
"""
from . import ideas as I
from . import paths as P
from . import taxonomy as T


def events():
    return P.read_jsonl(P.LIT)


def sources():
    out = {}
    for e in events():
        if e["ev"] == "add":
            out[e["id"]] = dict(id=e["id"], title=e["title"], ref=e["ref"], claim=e["claim"],
                                families=list(e.get("families", [])), ideas=list(e.get("ideas", [])),
                                author=e.get("author", "unknown"), t=e["t"])
        elif e["ev"] == "link" and e["id"] in out and e["idea"] not in out[e["id"]]["ideas"]:
            out[e["id"]]["ideas"].append(e["idea"])
    return out


def add(title, ref, claim, families=(), ideas=(), by=None):
    if not (title.strip() and ref.strip() and claim.strip()):
        raise SystemExit("a source needs --title, --ref (URL or arXiv id) and --claim (one line)")
    bad = [f for f in families if f not in T.known()]
    ns = I.nodes()
    bad += [i for i in ideas if i not in ns]
    if bad:
        raise SystemExit(f"unknown family or node: {bad}")
    dup = [s["id"] for s in sources().values() if s["ref"].strip().lower() == ref.strip().lower()]
    if dup:
        raise SystemExit(f"{ref} is already recorded as {dup[0]}; link it with `lab lit link {dup[0]} <idea>`")
    i = f"L{len([e for e in events() if e['ev'] == 'add']) + 1:03d}"
    P.append_jsonl(P.LIT, dict(ev="add", id=i, title=title, ref=ref, claim=claim, families=list(families),
                               ideas=list(ideas), author=I.author(by), t=I.now()))
    return i


def link(src, idea, by=None):
    if src not in sources():
        raise SystemExit(f"no source {src}")
    if idea not in I.nodes():
        raise SystemExit(f"no node {idea}")
    P.append_jsonl(P.LIT, dict(ev="link", id=src, idea=idea, author=I.author(by), t=I.now()))


def by_family():
    """{family: [source ids]}: sources tagged with the family or linked to a node of that family."""
    ns, out = I.nodes(), {f: [] for f in T.known()}
    for s in sources().values():
        fams = set(s["families"]) | {f for i in s["ideas"] if i in ns for f in ns[i]["families"]}
        for f in fams:
            out.setdefault(f, []).append(s["id"])
    return out


def by_idea():
    out = {}
    for s in sources().values():
        for i in s["ideas"]:
            out.setdefault(i, []).append(s["id"])
    return out


def text(ss):
    if not ss:
        return "no sources recorded (lab lit add --title ... --ref ... --claim ...)"
    return "\n".join(f"{s['id']} {s['title']} <{s['ref']}>\n    claim: {s['claim']}\n    families {s['families'] or '-'}"
                     f", ideas {s['ideas'] or '-'} ({s['author']})" for s in ss)

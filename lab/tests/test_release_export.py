"""Public export (tools/release/export.py): exclusions, relocation, identity scrub and hash records."""

import hashlib
import importlib.util
import io
import zipfile
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("export", Path(__file__).parents[2] / "tools/release/export.py")
export = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(export)


def zipped(members: dict[str, bytes]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for name, body in members.items():
            z.writestr(name, body)
    return buf.getvalue()


def test_scrub_and_relocation():
    text = (
        "cd /mnt/lustre/work/gehler/gfh527/learn2design && cat .journal/day-review/log.md\n"
        "user='gfh527', account='gehler'; usergfh527, accountgehler; /Users/sebastianboehler/x\n"
        "Thanks to Peter Gehler; keep my.journal as it is.\n"
    )
    out = export.rewrite_text(text)
    assert "cd /mnt/lustre/work/account/user/learn2design && cat journal/day-review/log.md" in out
    assert "user='user', account='account'; user user, account account; /Users/user/x" in out
    assert "Peter Gehler" in out and "my.journal" in out
    assert not export.FORBIDDEN.search(out.encode())


def test_transform_excludes_scrubs_zips_and_keeps_frozen_zips():
    member = b"path /mnt/lustre/work/gehler/gfh527/run\n"
    files = {
        "technical_report/persona-review-20261029.md": b"private",
        "research_artifact/explainer_video/out/a.mp4": b"\0video",
        "research_artifact/evidence/raw.zip": zipped({"a.txt": member}),
        "submissions/final-629/sub.zip": zipped({"a.txt": b"clean"}),
        ".journal/day/fused2/x.py": b"ROOT = '.journal/day'\n",
    }
    public, origin, excluded = export.transform(files)
    assert sorted(excluded) == [
        "research_artifact/explainer_video/out/a.mp4",
        "technical_report/persona-review-20261029.md",
    ]
    assert origin["journal/day/fused2/x.py"] == ".journal/day/fused2/x.py"
    assert public["journal/day/fused2/x.py"] == b"ROOT = 'journal/day'\n"
    assert (
        zipfile.ZipFile(io.BytesIO(public["research_artifact/evidence/raw.zip"])).read("a.txt")
        == b"path /mnt/lustre/work/account/user/run\n"
    )
    assert public["submissions/final-629/sub.zip"] == files["submissions/final-629/sub.zip"]


def test_hash_records_follow_changed_files():
    data = b"user gfh527\n"
    old = hashlib.sha256(data).hexdigest()
    files = {"a.txt": data, "catalog.json": f'{{"a.txt": "{old}"}}'.encode()}
    public, origin, _ = export.transform(files)
    export.fix_hashes(public, files, origin)
    new = hashlib.sha256(public["a.txt"]).hexdigest()
    assert public["catalog.json"] == f'{{"a.txt": "{new}"}}'.encode()

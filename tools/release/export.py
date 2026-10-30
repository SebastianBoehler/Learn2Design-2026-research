"""Build the public, fresh-history copy of this repository from the committed tree at HEAD.

The private repository stays the full record. The export
- leaves out private or internal files and bulky media (``EXCLUDE``),
- moves the hidden ``.journal/`` folder to ``journal/`` and formats maintained code afterwards,
- replaces cluster accounts and home paths with placeholders (``SCRUB``), also inside ZIP members,
- rewrites every full SHA-256 that names a changed file, so hash records stay consistent, and
- writes ``RELEASE_MANIFEST.json`` (private -> public path and hash for every changed file),
  and initialises a new git repository with one commit.

Usage: python tools/release/export.py OUT_DIR [--no-commit]
OUT_DIR must not exist. Nothing is pushed.
"""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import io
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

EXCLUDE = [
    "technical_report/submission-20261104/email-*.md",  # personal correspondence
    "technical_report/handoff-20261029-persona-review.md",  # simulated reviews by named judges
    "technical_report/persona-review-20261029.md",
    "docs/research/2026-10-14-handoff.md",  # names a billing account and its balance
    "docs/release/differometor-fast-pre-scrub.bundle",  # original differometor-fast history (cluster paths)
    "lab/correlated_proposals/ssh",  # wrapper around a local SSH socket
    "*/.mpl/*",  # matplotlib cache
    "*.controller.lock",
    "*.mp4",  # explainer renders: release assets, not source
    "dataset/dataset.h5",  # organizers' dataset: download from upstream
    "tools/release/*",  # this script and its test name the private strings they remove
    "lab/tests/test_release_export.py",
]
# ZIPs whose bytes are the submitted or tested artifact; they must stay identical (and are clean).
FROZEN_ZIPS = ["submissions/*.zip", "submissions/*/*.zip", "submissions/*/*/*.zip"]

RELOCATE = [(re.compile(r"(?<![\w.~-])\.journal(?=[/\"'`)\s]|$)", re.M), "journal")]
SCRUB = [  # placeholders keep the shape of the originals, so path and identifier validators still apply
    (re.compile(r"/mnt/lustre/work/gehler/gfh527"), "/mnt/lustre/work/account/user"),
    (re.compile(r"/mnt/lustre/work/gehler/u\b"), "/mnt/lustre/work/account/user"),
    (re.compile(r"/weka/gehler/gfh527"), "/weka/account/user"),
    (re.compile(r"/Users/sebastianboehler"), "/Users/user"),
    (re.compile(r"sebastianboehler"), "user"),
    (re.compile(r"(user|owner)gfh527"), r"\1 user"),
    (re.compile(r"accountgehler"), "account account"),
    (re.compile(r"gfh527"), "user"),
    (re.compile(r"gehler"), "account"),  # lowercase only: the Slurm account, never the name Gehler
]
FORBIDDEN = re.compile(rb"gfh527|sebastianboehler|gehler")
# Tests that check a combined fingerprint of frozen sources which contained a scrubbed path; conftest.py
# marks them as expected failures in the export.
SCRUBBED_FINGERPRINT_TESTS = [
    "lab/tests/test_exp072_runner_resource.py::test_frozen_source_file_matches_actual_campaign_fingerprint",
    "lab/tests/test_exp073_gate_resource.py::test_frozen_source_file_matches_actual_campaign_fingerprint",
    "lab/tests/test_exp074_recovery.py::test_frozen_source_matches_detached_executor_and_scientific_dependencies",
    "lab/tests/test_exp075_protocol_audit.py::test_historical_divergence_audit_passes_only_recorded_identity_gate",
    "lab/tests/test_exp075_protocol_audit.py::test_prelaunch_audit_rejects_prior_use_inside_its_evidence_horizon",
    "lab/tests/test_exp076_identity_runner.py::test_campaign_source_fingerprint_is_frozen_and_self_verifying",
]
SHA256 = re.compile(r"\b[0-9a-f]{64}\b")


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def committed_files() -> tuple[dict[str, bytes], dict[str, str]]:
    """Path -> bytes (a symlink's bytes are its target) and path -> git mode for every blob at HEAD."""
    out = subprocess.run(["git", "ls-tree", "-r", "-z", "HEAD"], cwd=ROOT, check=True, capture_output=True).stdout
    entries = [e.split(b"\t", 1) for e in out.split(b"\0") if e]
    blobs = [(meta.split()[2].decode(), path.decode()) for meta, path in entries if meta.split()[1] == b"blob"]
    modes = {path.decode(): meta.split()[0].decode() for meta, path in entries if meta.split()[1] == b"blob"}
    proc = subprocess.run(
        ["git", "cat-file", "--batch"],
        cwd=ROOT,
        check=True,
        capture_output=True,
        input="".join(f"{oid}\n" for oid, _ in blobs).encode(),
    )
    data, files, pos = proc.stdout, {}, 0
    for _, path in blobs:
        header_end = data.index(b"\n", pos)
        size = int(data[pos:header_end].split()[2])
        files[path] = data[header_end + 1 : header_end + 1 + size]
        pos = header_end + 1 + size + 1
    return files, modes


def matches(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(path, p) or fnmatch.fnmatch(Path(path).name, p) for p in patterns)


def as_text(data: bytes) -> str | None:
    if b"\0" in data:
        return None
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return None


def rewrite_text(text: str) -> str:
    for pattern, repl in RELOCATE + SCRUB:
        text = pattern.sub(repl, text)
    return text


def rewrite_zip(data: bytes) -> bytes:
    """Scrub text members, keeping member order, names (relocated), times and compression."""
    src, buf = zipfile.ZipFile(io.BytesIO(data)), io.BytesIO()
    with zipfile.ZipFile(buf, "w") as dst:
        for info in src.infolist():
            body = src.read(info)
            text = as_text(body)
            if text is not None:
                body = rewrite_text(text).encode("utf-8")
            info.filename = rewrite_text(info.filename)
            dst.writestr(info, body, compress_type=info.compress_type)
    return buf.getvalue()


def transform(files: dict[str, bytes]) -> tuple[dict[str, bytes], dict[str, str], list[str]]:
    """-> public files, public path -> private path, excluded private paths."""
    public, origin, excluded = {}, {}, []
    for path, data in sorted(files.items()):
        if matches(path, EXCLUDE):
            excluded.append(path)
            continue
        new_path = rewrite_text(path)
        if path.endswith(".zip") and not matches(path, FROZEN_ZIPS):
            new = rewrite_zip(data)
        else:
            text = as_text(data)
            new = data if text is None else rewrite_text(text).encode("utf-8")
        public[new_path], origin[new_path] = new, path
    return public, origin, excluded


def fix_hashes(public: dict[str, bytes], files: dict[str, bytes], origin: dict[str, str]) -> int:
    """Replace recorded hashes of changed files until no record points at an old hash."""
    for rounds in range(1, 11):
        remap = {sha(files[origin[p]]): sha(d) for p, d in public.items() if d != files[origin[p]]}
        changed = 0
        for path, data in public.items():
            text = as_text(data)
            if text is None or not SHA256.search(text):
                continue
            new = SHA256.sub(lambda m: remap.get(m.group(0), m.group(0)), text)
            if new != text:
                public[path], changed = new.encode("utf-8"), changed + 1
        if not changed:
            return rounds
    raise RuntimeError("hash records did not settle in 10 rounds")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", type=Path)
    ap.add_argument("--no-commit", action="store_true")
    args = ap.parse_args()
    if args.out.exists():
        sys.exit(f"{args.out} exists; choose a new directory")

    files, modes = committed_files()
    public, origin, excluded = transform(files)
    rounds = fix_hashes(public, files, origin)
    leftovers = sorted(p for p, d in public.items() if FORBIDDEN.search(d) and not matches(p, FROZEN_ZIPS))

    for path, data in public.items():
        target = args.out / path
        target.parent.mkdir(parents=True, exist_ok=True)
        mode = modes[origin[path]]
        if mode == "120000":
            target.symlink_to(data.decode())
        else:
            target.write_bytes(data)
            if mode == "100755":
                target.chmod(0o755)
    # shorter relocated paths can change line breaks in maintained code
    subprocess.run(["make", "format"], cwd=args.out, check=True, capture_output=True)
    for path in public:
        if modes[origin[path]] != "120000":
            public[path] = (args.out / path).read_bytes()

    changed = [
        {"private_path": origin[p], "public_path": p, "private_sha256": sha(files[origin[p]]), "public_sha256": sha(d)}
        for p, d in sorted(public.items())
        if d != files[origin[p]] or p != origin[p]
    ]
    head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    manifest = {
        "source_commit": head.strip(),
        "files": len(public),
        "excluded": excluded,
        "changed": changed,
        "hash_rounds": rounds,
        "leftover_identity_strings": leftovers,
        "scrubbed_fingerprint_tests": SCRUBBED_FINGERPRINT_TESTS,
    }
    (args.out / "RELEASE_MANIFEST.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(f"{len(public)} files, {len(excluded)} excluded, {len(changed)} changed, leftovers: {len(leftovers)}")

    if not args.no_commit:
        git = lambda *a: subprocess.run(["git", *a], cwd=args.out, check=True, capture_output=True)  # noqa: E731
        git("init", "-q", "-b", "main")
        git("add", "-A", "-f")
        git("commit", "-q", "-m", f"Learn2Design 2026 research artifact (from private {head.strip()[:12]})")
    return 1 if leftovers else 0


if __name__ == "__main__":
    sys.exit(main())

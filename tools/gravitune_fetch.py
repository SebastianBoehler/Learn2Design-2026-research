#!/usr/bin/env python3
"""Download the GraviTune-Dataset (Klimesch & Krenn, MIT) at a pinned commit into tools/gravitune_cache/.

  gravitune_fetch.py [--commit SHA] [--jobs 8] [--stripe K/N]

Files come from raw.githubusercontent.com/<commit>/...; every file is checked against its git blob
SHA-1 from the commit tree (tree.json), so a partial or corrupted download is redone. Re-runs skip
verified files. examples/*.py (h5_json, summarize_dataset) are fetched too; the re-score imports them.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import socket
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

socket.setdefaulttimeout(120)  # a stalled raw.githubusercontent read otherwise hangs forever
CACHE = Path(__file__).resolve().parent / "gravitune_cache"
REPO = "artificial-scientist-lab/GraviTune-Dataset"
COMMIT = "75608e0b1af17d6a8c2b8d67736b67d2cf13379f"


def blob_sha(p):
    h = hashlib.sha1(b"blob %d\0" % p.stat().st_size)
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def tree(commit):
    t = CACHE / "tree.json"
    if not t.exists():
        out = subprocess.run(
            ["gh", "api", f"repos/{REPO}/git/trees/{commit}?recursive=1"], check=True, capture_output=True
        ).stdout
        t.write_bytes(out)
    d = json.loads(t.read_text())
    assert not d["truncated"]
    return [
        x
        for x in d["tree"]
        if x["type"] == "blob"
        and (
            (x["path"].startswith("files/") and x["path"].endswith(".h5"))
            or (x["path"].startswith("examples/") and x["path"].endswith(".py"))
        )
    ]


def fetch(item, commit):
    dst = CACHE / item["path"]
    if dst.exists() and dst.stat().st_size == item["size"] and blob_sha(dst) == item["sha"]:
        return "skip"
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + ".part")
    for attempt in range(4):
        try:
            urllib.request.urlretrieve(f"https://raw.githubusercontent.com/{REPO}/{commit}/{item['path']}", tmp)
            if blob_sha(tmp) == item["sha"]:
                tmp.rename(dst)
                return "ok"
        except Exception as ex:  # retry on network errors
            err = repr(ex)
    return f"FAIL {item['path']} {locals().get('err', 'sha mismatch')}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--commit", default=COMMIT)
    ap.add_argument("--jobs", type=int, default=8)
    ap.add_argument("--stripe", default="0/1")
    a = ap.parse_args()
    k, n = map(int, a.stripe.split("/"))
    items = [x for i, x in enumerate(tree(a.commit)) if i % n == k]
    done = {"ok": 0, "skip": 0}
    with ThreadPoolExecutor(a.jobs) as ex:
        for i, r in enumerate(ex.map(lambda x: fetch(x, a.commit), items), 1):
            if r in done:
                done[r] += 1
            else:
                print(r, flush=True)
            if i % 200 == 0:
                print(i, "/", len(items), done, flush=True)
    print("done", done, "of", len(items), flush=True)
    sys.exit(0 if sum(done.values()) == len(items) else 1)


if __name__ == "__main__":
    main()

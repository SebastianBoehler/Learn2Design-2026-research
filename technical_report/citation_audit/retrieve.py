"""Chunk every cited source, embed (bge-small) + BM25, and retrieve evidence passages per claim.

Queries per citation: the claim sentence (LaTeX stripped) plus short paraphrased sub-claims (queries.json).
Hybrid score = cosine (normalised) + BM25 (normalised); top 5 chunks per query, restricted to the cited source.
Output: evidence.json {key: [{query, chunks: [{score, text}]}]}.
"""

import json
import re
import sys
from pathlib import Path

import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

HERE = Path(__file__).parent
SRC = HERE / "src"


def clean_tex(s: str) -> str:
    s = re.sub(r"\\cite[pt]?\{[^}]*\}", "", s)
    s = re.sub(r"\\(textbf|emph|textit)\{([^}]*)\}", r"\2", s)
    s = re.sub(r"\$([^$]*)\$", r"\1", s)
    s = s.replace("\\,", " ").replace("{", "").replace("}", "").replace("~", " ")
    return re.sub(r"\s+", " ", re.sub(r"\\[a-zA-Z]+", " ", s)).strip()


def chunks(text: str, size: int = 160, overlap: int = 40) -> list:
    words = re.sub(r"-\n(\w)", r"\1", text).split()
    return [" ".join(words[i : i + size]) for i in range(0, max(1, len(words) - overlap), size - overlap)]


def main():
    claims = json.loads((HERE / "claims.json").read_text())
    extra = json.loads((HERE / "queries.json").read_text())
    model = SentenceTransformer("BAAI/bge-small-en-v1.5")
    out = {}
    for key, v in claims.items():
        f = SRC / f"{key}.txt"
        if not f.exists() or f.stat().st_size < 200:
            out[key] = {"error": "no source text"}
            continue
        ch = chunks(f.read_text(errors="ignore"))
        emb = model.encode(ch, normalize_embeddings=True, batch_size=32)
        bm = BM25Okapi([c.lower().split() for c in ch])
        res = []
        for q in [clean_tex(c) for c in v["claims"]] + extra.get(key, []):
            qe = model.encode(
                ["Represent this sentence for searching relevant passages: " + q], normalize_embeddings=True
            )[0]
            cos = emb @ qe
            b = np.array(bm.get_scores(q.lower().split()))
            score = (cos - cos.min()) / (np.ptp(cos) + 1e-9) + (b - b.min()) / (np.ptp(b) + 1e-9)
            top = np.argsort(-score)[:5]
            res.append(
                {
                    "query": q,
                    "chunks": [
                        {"score": round(float(score[i]), 3), "cos": round(float(cos[i]), 3), "text": ch[i]} for i in top
                    ],
                }
            )
        out[key] = {"n_chunks": len(ch), "results": res}
        print(key, len(ch), "chunks", file=sys.stderr)
    (HERE / "evidence.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()

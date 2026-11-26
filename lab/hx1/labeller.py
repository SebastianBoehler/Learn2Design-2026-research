"""Blind method-family labeller (Opus 5.5): sees title, mechanism and code only, never the arm or the round."""
import json, re

import llm
from families import FAMILIES

SYSTEM = ("You are a careful research assistant coding proposed search methods into families for a study. "
          "Follow the codebook exactly. Output only the requested JSON.")
RULE = """Each approach is a complete search method for a continuous interferometer design problem (a Python module
with search(ctx), optionally prepare(train)). Assign exactly one primary code: the family that carries the approach's
key idea, i.e. what distinguishes it from plain gradient descent from library or random starts. Judge by what the code
actually does as well as by what the text claims. A secondary code may name the next most important ingredient."""


def label(title, mechanism, code, tag, model="opus"):
    code = code if len(code) < 9000 else code[:9000] + "\n# ... (truncated)"
    table = "\n".join(f"| {k} | {v} |" for k, v in FAMILIES.items())
    prompt = (f"{RULE}\n\n| Code | Family |\n|---|---|\n{table}\n\nApproach to code:\nTITLE: {title}\n"
              f"MECHANISM: {mechanism}\n```python\n{code}\n```\n\n"
              'Return only a JSON object with keys "code" (one code from the table), "secondary" (a second code or '
              'null) and "confidence" (high/medium/low).')
    res = llm.call(prompt, model, SYSTEM, tag)
    m = re.search(r"\{.*\}", res["text"], re.S)
    out = {"code": "UNPARSED", "secondary": None, "confidence": None}
    if m:
        try:
            out.update(json.loads(m.group(0)))
        except json.JSONDecodeError:
            pass
    if out["code"] not in FAMILIES:
        out["code"] = "UNPARSED"
    out.update(prompt=prompt, raw=res["text"], cost=res["cost"])
    return out

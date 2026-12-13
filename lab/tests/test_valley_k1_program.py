"""Agent start programs (lab.valley_next.k1.run_program): isolation, determinism, validation."""
import json

import numpy as np
import pytest

from lab.valley_next.k1 import export_rejects, run_program
from lab.tests.test_valley_k1 import run_dir

GOOD = """
import numpy as np
def generate(rejects, n, seed):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        row = []
        for p in rejects["parameters"]:
            lo, hi = p["low"], p["high"]
            if p["scale"] == "angular":
                lim = 180.0 / (p["chart_gamma"] or 1.0) * 0.9
                lo, hi = max(lo, -lim), min(hi, lim)
            row.append(lo + (hi - lo) * rng.uniform(.05, .95))
        out.append(row)
    return out
"""


def setup(tmp_path, body):
    run, _, _ = run_dir(tmp_path)
    rej = tmp_path / "rejects.json"
    export_rejects.main([str(run), "--out", str(rej)])
    prog = tmp_path / "prog" / "program.py"
    prog.parent.mkdir()
    prog.write_text(body)
    return prog, rej


def test_program_output_is_written_and_loads(tmp_path):
    prog, rej = setup(tmp_path, GOOD)
    out = run_program.make(prog, rej, 3, "test", lanes=12, out=tmp_path / "s")
    data = json.loads(open(out["file"]).read())
    assert out["start_file"] == "k1-prog-test-s3-n12" and len(data["designs"]) == 12
    assert data["provenance"]["kind"] == "agent-program" and data["provenance"]["seed"] == 3
    other = run_program.make(prog, rej, 4, "test", lanes=12, out=tmp_path / "s")
    assert np.array(json.loads(open(other["file"]).read())["designs"]).tolist() != data["designs"]


def test_nondeterministic_or_out_of_box_programs_are_refused(tmp_path):
    prog, rej = setup(tmp_path, GOOD.replace("default_rng(seed)", "default_rng()"))
    with pytest.raises(RuntimeError):
        run_program.make(prog, rej, 1, "test", lanes=8, out=tmp_path / "s")
    prog.write_text(GOOD.replace("rng.uniform(.05, .95)", "1.0"))
    with pytest.raises(ValueError):
        run_program.make(prog, rej, 1, "test", lanes=8, out=tmp_path / "t")

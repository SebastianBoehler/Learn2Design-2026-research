"""Load the replay source and topology on CPU without evaluating an optimizer batch."""

from hashlib import sha256
from importlib.metadata import version
import json
from pathlib import Path
import sys
import tempfile
import zipfile

import jax
import numpy as np


HERE = Path(__file__).resolve().parent


def check(root, receipt):
    sys.path[:0] = [str(root / name) for name in ("dff/src", "fused2")]
    import differometor_fast as dff
    import s2ft_base as base
    from skeleton_moves import make_grad_eval

    assert jax.devices()[0].platform == "cpu"
    assert jax.config.jax_enable_x64
    spec = json.loads((root / "input/input.json").read_bytes())
    orders = json.loads((root / "input/arm-orders.json").read_bytes())
    assert orders["audition_a"] == orders["audition_b"] == orders["reverse"][::-1]
    assert orders["canonical"] == list(range(128))
    with np.load(root / "input/checkpoint.npz", allow_pickle=False) as state:
        width = state["logits"].shape[1]
        assert state["audition"].tolist() == orders["audition_a"]
        assert np.isfinite(state["moment"]).all() and (state["second_moment"] >= 0).all()
        assert sum(state["best"] >= 1000) == 7
    problem = dff.make_fast_objective(spec["seed"], kind="root", max_time=1e9)._problem
    assert problem.topology_string == spec["topology"]
    bounds = np.asarray(problem.bounds)
    assert bounds.shape == (2, width)
    evaluator = make_grad_eval(problem, bounds, 16)
    assert callable(evaluator) and callable(base.adam_direction)
    return dict(archive_sha256=receipt["archive_sha256"], topology=spec["topology"],
                topology_seed=spec["seed"], parameter_count=width,
                dfbench=version("dfbench"), differometor=version("differometor"),
                jax=jax.__version__, jaxlib=jax.lib.__version__, device=str(jax.devices()[0]),
                evaluated_batches=0, optimizer_updates=0, status="local_import_and_topology_pass")


if __name__ == "__main__":
    bundle = HERE / "long-confirmation-inputs.zip"
    receipt = json.loads((HERE / "long-confirmation-inputs.json").read_bytes())
    assert sha256(bundle.read_bytes()).hexdigest() == receipt["archive_sha256"]
    with tempfile.TemporaryDirectory(prefix="l2d-replay-check-") as directory:
        root = Path(directory)
        with zipfile.ZipFile(bundle) as z:
            assert {name: sha256(z.read(name)).hexdigest() for name in z.namelist()} == receipt["members"]
            z.extractall(root)
        print(json.dumps(check(root, receipt), indent=2))

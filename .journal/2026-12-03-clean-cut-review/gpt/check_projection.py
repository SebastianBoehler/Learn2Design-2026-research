"""Reproduce the timing and detector scope of DX1's heuristic using a toy aux objective."""
import json

import jax
import jax.numpy as jnp
import numpy as np

from lab.dx1.opt import Chart, build_step

jax.config.update("jax_enable_x64", True)
pairs = [["boundary", "power"], ["mirror", "reflectivity"]]
chart = Chart("box", pairs, [0.0, 0.0], [200.0, 1.0])


def probe(hard_at_start, detector_at_start, lr):
    def objective(x):
        power, reflection = x
        hard = hard_at_start * power / 20.0 * reflection / 0.5
        soft = 0.1 * power
        detector = detector_at_start * power / 20.0
        aux = {
            "sensitivity_loss": -reflection,
            "is_feasible": (hard <= 3.5e6) & (soft <= 2000) & (detector <= 0.01),
            "power_values": {"hard": jnp.array([hard]), "soft": jnp.array([soft]),
                             "detector": jnp.array([detector])},
        }
        return -reflection, aux

    step = build_step(objective, chart, [0], "proj")
    physical = np.array([[20.0, 0.5]])
    y = jnp.asarray(chart.from_x(physical))
    state = (y, jnp.zeros_like(y), jnp.zeros_like(y), jnp.zeros(1),
             jnp.array([lr]), jnp.full((1,), jnp.inf), y)
    after, _, _ = step(state, jnp.zeros(1))
    v0, v1 = physical[0], chart.to_x(np.asarray(after[0]))[0]

    def measure(x):
        _, aux = objective(jnp.asarray(x))
        return {"physical": x.tolist(), "feasible": bool(aux["is_feasible"]),
                "powers": {k: float(v[0]) for k, v in aux["power_values"].items()}}

    return {"before": measure(v0), "next": measure(v1), "logged_best_before_update": (
        float(after[5][0]) if np.isfinite(after[5][0]) else None
    )}


if __name__ == "__main__":
    print(json.dumps({"pre_step_cap_delayed": probe(3.43e6, 0.001, 0.05),
                      "detector_cap_unprojected": probe(0.7e6, 0.025, 0.0)}, indent=2))

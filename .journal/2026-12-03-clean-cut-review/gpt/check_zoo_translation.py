"""Reproduce the broadband Zoo spectrum comparison and probe its in-grid translation."""
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import time

import jax
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem
from lab.structgen.zoo import parse, values_for

HERE = Path(__file__).parent
jax.config.update("jax_enable_x64", True)


if __name__=="__main__":
    start = time.monotonic()
    text = (HERE/"zoo-type5-kat.txt").read_text()
    topology, values = parse(text)
    with redirect_stdout(sys.stderr):
        problem = UIFOProblem(size=3, topology=topology)
    x, hit = values_for(problem.optimization_pairs, values, problem.bounds)
    freq = np.ravel(problem.frequencies)
    table = np.genfromtxt(HERE/"zoo-type5-strain.csv", delimiter=",", names=True)
    ref = np.ravel(problem._target_sensitivities)
    zoo_log = lambda key: np.interp(np.log10(freq),np.log10(table["freq_aligo"]),np.log10(table[key]))
    log = zoo_log("strain_best")-np.log10(ref)
    _, aux = problem.objective_function_aux(jnp.asarray(x))
    print(json.dumps({"topology":topology,"parameter_hits":hit,"parameter_count":problem.n_params,
                      "mean_regridded_Zoo_loss_vs_stock_reference":float(log.mean()),
                      "median_csv_ali_vs_stock_logerror":float(np.median(np.abs(zoo_log("strain_aligo")-np.log10(ref)))),
                      "max_csv_ali_vs_stock_logerror":float(np.max(np.abs(zoo_log("strain_aligo")-np.log10(ref)))),
                      "regridded_Zoo_loss_by_third":[float(v.mean()) for v in np.array_split(log,3)],
                      "mapped_design_stock_loss":float(aux["sensitivity_loss"]),
                      "mapped_design_stock_feasible":bool(aux["is_feasible"]),
                      "mapped_design_stock_caps":{k:float(v.max()) for k,v in aux["power_values"].items()},
                      "seconds":time.monotonic()-start},indent=2))

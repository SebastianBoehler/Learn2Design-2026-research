"""Method families for the blind labeller and the steered arm's assignments, fixed in the HX1 protocol
(amended before any scored round with the owner's seeded families: GEN, FLOOD, DYN, FREQ, CHART)."""
FAMILIES = {
    "LIB": "library/transplant variants (donor selection, transplanting, mixing or recombining solved designs)",
    "PHYS": "physics-constructed starts from first principles (resonance conditions, power routing into the arms, "
            "writing a designed configuration from the topology)",
    "READOUT": "readout/signal-extraction network construction (designing the detection path and output ports)",
    "LOCK": "resonance/lock handling during search (holding, re-imposing or re-finding cavity locks)",
    "CHART": "physics-reshaped coordinates (e.g. tunings relative to the nearest resonance in linewidth units, "
             "so the narrow resonance canyon becomes a wide basin)",
    "GEN": "learned generative models over designs conditioned on topology (flow matching, normalizing flows, "
           "diffusion, VAEs trained on the library/dataset, sampled as starts)",
    "SURR": "learned surrogates or learned proposal rankers guiding which designs to evaluate",
    "MF": "multi-fidelity, reduced-model screening or racing (short auditions, successive halving, bandits)",
    "FREQ": "frequency-grid schedule, coarse-to-fine (search on few frequencies early, all 50 later)",
    "FLOOD": "flooding / great deluge or threshold acceptance (accept any move below a falling water level)",
    "DYN": "inertial or noisy dynamics with annealed temperature (heavy-ball momentum, Langevin, HMC)",
    "GLOBAL": "other global stochastic search (simulated annealing, basin hopping, perturb-and-restart, kicks)",
    "POP": "population/evolutionary search (GA, DE, CMA-ES, crossover between designs)",
    "QN": "quasi-Newton or second-order local search (L-BFGS, Newton, trust region, line searches)",
    "OTHER": "anything that fits none of the above, including plain multistart of a local optimizer",
}
ASSIGNABLE = [k for k in FAMILIES if k != "OTHER"]

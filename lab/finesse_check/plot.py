"""Summary figure of the Finesse cross-check (runs in .venv-finesse): out/crosscheck.png."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

C = "lab/finesse_check/out/curves/"


def main():
    voy = np.load(C + "voyager-broadband.npz")
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.2))
    for a, (name, title) in zip(
        ax,
        [
            ("r3-0-650941223", "deepest broadband (r3-0, -0.815)"),
            ("gt-simplified-6", "GraviTune pruned idx 6 (open circulator ports)"),
            ("fac-0-82486105", "fac-0: Finesse default ordering (KLU round-off)"),
        ],
    ):
        z = np.load(C + name + ".npz")
        a.loglog(voy["freqs"], voy["sens_diff"], "k:", label="Voyager reference")
        a.loglog(z["freqs"], z["sens_diff"], "C0-", lw=2.5, alpha=0.6, label="differometor 0.0.5")
        a.loglog(z["freqs"], z["sens_fin"], "C3--", label="Finesse 3.0.2")
        a.set_title(title, fontsize=10)
        a.set_xlabel("f [Hz]")
        a.grid(alpha=0.3, which="both")
    ax[0].set_ylabel("strain sensitivity [1/sqrt(Hz)]")
    ax[0].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig("lab/finesse_check/out/crosscheck.png", dpi=130)


if __name__ == "__main__":
    main()

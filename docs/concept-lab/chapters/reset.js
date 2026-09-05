import { element, evidenceBadge } from "../components.js";
import { createResetLandscape } from "../reset-landscape.js";

export function renderReset(root) {
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "When progress stalls, what should a reset actually change?" }),
    element("p", { className: "lede", text: "The optimizer has a position, a memory of earlier gradients, and a saved best feasible design. A reset can change one of these without erasing the others. Those choices lead to different futures on the same landscape." }),
    evidenceBadge("schematic", "analytic surface + browser Adam", "Computed teaching trajectories; exact state transitions; no measured reset advantage implied."),
    createResetLandscape(),
    element("h3", { text: "A reset does not have to mean starting over." }),
    element("dl", { className: "search-vocabulary" }, [
      element("dt", { text: "Clear optimizer memory" }), element("dd", { text: "Keep the position and set Adam’s first moment m, second moment v, and step counter t to zero. This removes accumulated direction and scale estimates. It cannot transport the search out of a basin by itself." }),
      element("dt", { text: "Reanchor to the archive" }), element("dd", { text: "Return to the best feasible point already found, optionally clearing optimizer state. The version shown here clears it. This can recover a useful region after a chain wanders, but revisiting a point does not guarantee new progress." }),
      element("dt", { text: "Restart elsewhere" }), element("dd", { text: "Draw a new initialization and clear optimizer state. This buys a different basin opportunity at the cost of abandoning the current local trajectory. Keep the archive so an unsuccessful restart does not erase the best result." }),
      element("dt", { text: "Perturb locally" }), element("dd", { text: "Move a limited distance from the current or archived point, then resume search. This explores a neighborhood; its direction and scale determine whether it stays useful or violates a constraint. It is different from drawing a completely new initialization." }),
      element("dt", { text: "Restart the step schedule" }), element("dd", { text: "Change the learning-rate schedule while keeping the position. Whether moments also reset is a separate choice that an implementation must specify." }),
    ]),
    element("h3", { text: "When to reset is a second decision." }),
    element("p", { text: "A fixed schedule acts at predetermined fractions of the budget. A stagnation trigger waits for a period without feasible improvement. A learned controller could use recent loss, validity, gradient statistics, and remaining time to select an action. Compare these policies across held-out topologies under equal total time; resetting more often is not automatically better." }),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "continue: (θ, m, v, t) → (θ, m, v, t)" }),
      element("p", { className: "equation", text: "clear memory: (θ, m, v, t) → (θ, 0, 0, 0)" }),
      element("p", { className: "equation", text: "reanchor + clear: (θ, m, v, t) → (θ★, 0, 0, 0)" }),
      element("p", { text: "Every arm preserves the feasible archive at the fork and may improve its own copy afterward. The shared object is the starting checkpoint, not the future gradient: after positions diverge, each trajectory must evaluate its own gradient." }),
    ]),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "There is no topology-independent winner assumed here." }),
      element("p", { text: "Submission 48 uses archive reanchor plus Adam reset at 20% and 60% of the scored clock. The toy lets you understand that mechanism; the paired experiments in the next section determine what the real implementation achieved." }),
    ]),
  ]));
}

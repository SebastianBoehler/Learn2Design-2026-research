import { element, evidenceBadge, explanation, metric } from "../components.js";
import { createLandscapeExperience } from "../landscape-3d.js";
import { geometryStudies } from "../geometry-studies.js";
import { metaLearningApproaches } from "../meta-learning.js";

export function renderMetaSearch(root) {
  const vocabulary = [
    ["Parallel multistart", "Several local trajectories explore one topology from different initial points."],
    ["Per-instance selection", "Topology and early trajectory features choose among a small safe portfolio."],
    ["Learning to optimize", "One search policy is trained for performance across a distribution of related problems."],
  ];
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "One rule must search many different landscapes." }),
    element("p", {
      className: "lede",
      text: "Learn2Design is a nested optimization problem: search deeply inside each fixed topology, then judge whether the same search policy transfers across unseen topologies.",
    }),
    evidenceBadge("schematic", "EXP-072 source semantics and official scoring rule", "Paths are illustrative; no UIFO landscape is reconstructed."),
    element("section", { className: "concept-section" }, [
      element("p", { text: "Three kinds of geometry appear in this article: the optical graph describes connections in an instrument; parameter space describes possible settings; a loss landscape attaches one number to every setting. A 3D landscape adds loss as height above two chosen coordinates. That height is not a third spatial dimension of the detector." }),
      element("h3", { text: "Read a landscape as a map of possible designs" }),
      element("p", { text: "Each horizontal location represents one candidate setting, not a place inside the detector. Height and brightness encode teaching loss; lower and brighter is better. Hatching marks a separate feasibility failure. Follow the diamond to see why the lowest visited point is not always the best scoreable design." }),
      createLandscapeExperience(),
      element("p", { className: "muted", text: "This is a perspective rendering of an analytic teaching surface, not measured UIFO geometry. EXP-072 preserved the control start as chain 0 and sampled seven additional starts. It did not launch eight copies from one identical point. The scripted replay isolates one illustrative archive reanchor; submission 48 applies archive reanchor and Adam reset at 20% and 60% of its scored clock." }),
      element("p", { text: "Switch to the contour map to see basin shapes without perspective hiding them. Scrub past 58% to inspect the dashed reanchor. Pause and switch topology at the same progress to compare how the same starting coordinates sit in a different landscape." }),
      element("p", { text: "Switch topology and the surface, infeasible region, and useful trajectories all change. Meta-learning does not seek one point shared by every surface. It seeks one policy that chooses productive search behavior for each unseen topology." }),
    ]),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "s(π, G) = min feasible loss found by policy π on topology G within four hours" }),
      element("p", { className: "equation", text: "π* ≈ arg minπ  E_G[s(π, G)]" }),
      element("p", { text: "The leaderboard estimates this outer expectation with the arithmetic mean over ten hidden topologies. It does not certify that π found the true global minimum of every landscape." }),
    ]),
    element("section", { className: "interactive-panel" }, [
      element("h3", { text: "Does boundary behavior appear as geometry?" }),
      element("p", { text: "Only indirectly. A topology graph, the simulator, the parameter map, and the feasibility constraints together induce a constrained loss landscape. Near a parameter limit, the sigmoid map compresses physical motion; that coordinate effect is different from a topology having a deep basin." }),
      evidenceBadge("measured", "EXP-020 boundary-tail screen", "Projected boundary methods lost 0/3 pairs; sigmoid Adam improved all three common checkpoints."),
      element("div", { className: "metric-grid three" }, [
        metric("Sigmoid mean loss", "2.721843", "improved 3/3 checkpoints"),
        metric("Projected mean loss", "3.186407", "won 0/3 paired seeds"),
        metric("Projected feasibility", "0.21–0.37%", "left the feasible region quickly"),
      ]),
      element("p", { text: "This screen rejected the tested projection and freezing variants at its checkpoints. It does not prove that the topology has a deep basin there. A more precise hypothesis is that useful low-loss regions sometimes run near a box face along a thin feasible corridor, whose orientation and connectivity change with topology." }),
    ]),
    geometryStudies(),
    metaLearningApproaches(),
    element("dl", { className: "search-vocabulary" }, vocabulary.flatMap(([title, description]) => [
      element("dt", { text: title }), element("dd", { text: description }),
    ])),
    explanation(
      "Can one optimizer still be general?",
      "Yes, relative to the structured distribution of optical topologies. The defensible goal is strong expected best-feasible performance on unseen members of that family—not a universal global-optimization guarantee over all possible functions.",
    ),
  ]));
}

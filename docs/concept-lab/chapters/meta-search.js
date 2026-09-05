import { element, evidenceBadge, explanation, metric } from "../components.js";
import { createLandscapeExperience } from "../landscape-3d.js";
import { svgElement } from "../plots.js";


const INK = "#151714";
const MUTED = "#5f625c";
const TEAL = "#006f68";
const ORANGE = "#c76700";
const PAPER = "#f7f7f3";

function textNode(text, x, y, attributes = {}) {
  const node = svgElement("text", {
    x, y, fill: attributes.fill ?? INK,
    "font-size": attributes.size ?? 15,
    "font-weight": attributes.weight ?? 500,
    "text-anchor": attributes.anchor ?? "start",
  });
  node.textContent = text;
  return node;
}

function coordinateEdgeFigure() {
  const svg = svgElement("svg", {
    viewBox: "0 0 240 135", width: "100%", role: "img",
    "aria-label": "Steps in physical coordinates shrink as a sigmoid parameterization approaches a bound",
  });
  svg.append(
    svgElement("line", { x1: 20, y1: 78, x2: 220, y2: 78, stroke: INK, "stroke-width": 2 }),
    svgElement("line", { x1: 220, y1: 37, x2: 220, y2: 98, stroke: ORANGE, "stroke-width": 3 }),
    textNode("physical bound", 218, 25, { size: 11, fill: ORANGE, anchor: "end" }),
  );
  [[55, 30], [108, 23], [153, 15], [185, 8], [204, 4]].forEach(([x, step]) => {
    svg.append(
      svgElement("circle", { cx: x, cy: 78, r: 4, fill: TEAL }),
      svgElement("path", { d: `M ${x + 6} 78 L ${x + 6 + step} 78`, stroke: TEAL, "stroke-width": 2 }),
    );
  });
  svg.append(
    textNode("equal-sized changes in z", 20, 113, { size: 11, fill: MUTED }),
    textNode("produce smaller motion in θ", 20, 129, { size: 11, weight: 700 }),
  );
  return svg;
}

function feasibleCorridorFigure() {
  const svg = svgElement("svg", {
    viewBox: "0 0 240 135", width: "100%", role: "img",
    "aria-label": "Schematic low-loss contours intersecting a thin feasible corridor near a parameter bound",
  });
  svg.append(
    svgElement("rect", { x: 20, y: 20, width: 200, height: 82, fill: "#f0e4dc" }),
    svgElement("path", { d: "M 20 88 C 75 70 115 92 220 48 L 220 67 C 130 105 78 86 20 104 Z", fill: "#d9eeea" }),
    svgElement("ellipse", { cx: 185, cy: 61, rx: 45, ry: 29, fill: "none", stroke: MUTED, "stroke-width": 1.5 }),
    svgElement("ellipse", { cx: 185, cy: 61, rx: 26, ry: 17, fill: "none", stroke: MUTED, "stroke-width": 1.5 }),
    svgElement("circle", { cx: 185, cy: 61, r: 5, fill: TEAL }),
    textNode("feasible corridor", 20, 122, { size: 11, weight: 700 }),
    textNode("low loss near a box face", 220, 14, { size: 11, fill: MUTED, anchor: "end" }),
  );
  return svg;
}

function portfolioFigure() {
  const svg = svgElement("svg", {
    viewBox: "0 0 240 135", width: "100%", role: "img",
    "aria-label": "Four complementary search roles contributing feasible discoveries to a shared archive",
  });
  const roles = [["exploit", 35, 34], ["diverse start", 172, 34], ["tangent", 35, 98], ["global probe", 172, 98]];
  roles.forEach(([label, x, y]) => {
    svg.append(
      svgElement("circle", { cx: x, cy: y, r: 16, fill: PAPER, stroke: TEAL, "stroke-width": 2 }),
      svgElement("path", { d: `M ${x + (x < 100 ? 17 : -17)} ${y} L ${x < 100 ? 103 : 137} 68`, stroke: TEAL, "stroke-width": 1.5 }),
      textNode(label, x, y + (y < 68 ? -23 : 29), { size: 10, anchor: "middle" }),
    );
  });
  svg.append(
    svgElement("rect", { x: 103, y: 51, width: 34, height: 34, fill: TEAL }),
    textNode("best", 120, 65, { size: 10, fill: "#fff", weight: 700, anchor: "middle" }),
    textNode("feasible", 120, 77, { size: 9, fill: "#fff", anchor: "middle" }),
  );
  return svg;
}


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
      element("p", { text: "Switch to the contour map to see basin shapes without perspective hiding them. Scrub past 58% to inspect the dashed reanchor. Switch topology at the same progress to compare how the same starting coordinates sit in a different landscape." }),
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
    element("div", { className: "concept-grid" }, [
      element("section", { className: "concept-card" }, [
        element("h3", { text: "1. Coordinate geometry" }), coordinateEdgeFigure(),
        element("p", { text: "Sigmoid compression was useful: it reduced physical step size near bounds while preserving the incumbent." }),
      ]),
      element("section", { className: "concept-card" }, [
        element("h3", { text: "2. Landscape hypothesis" }), feasibleCorridorFigure(),
        evidenceBadge("schematic", "geometry interpretation", "The feasible corridor and contours have not been reconstructed from UIFO."),
        element("p", { text: "Depth alone is insufficient. Basin volume, barriers, curvature, and feasible-manifold thickness determine whether a run can reach the low region." }),
      ]),
      element("section", { className: "concept-card" }, [
        element("h3", { text: "3. Search consequence" }), portfolioFigure(),
        evidenceBadge("inferred", "EXP-020 mechanism plus multistart framing", "This portfolio is a research design, not a measured winner."),
        element("p", { text: "“Parallelize complementary search roles” is a hypothesis to test: compare their discoveries under the same total clock and protect the best feasible archive. The schematic does not establish that more chains, shared moments, or a learned policy will improve the score." }),
      ]),
    ]),
    element("div", { className: "concept-grid" }, vocabulary.map(([title, description]) =>
      element("section", { className: "concept-card" }, [
        element("h3", { text: title }),
        element("p", { text: description }),
      ]),
    )),
    explanation(
      "Can one optimizer still be general?",
      "Yes, relative to the structured distribution of optical topologies. The defensible goal is strong expected best-feasible performance on unseen members of that family—not a universal global-optimization guarantee over all possible functions.",
    ),
  ]));
}

import { element, evidenceBadge, explanation } from "../components.js";
import { svgElement } from "../plots.js";


function interferometerDemo() {
  const wrapper = element("section", { className: "interactive-panel" });
  const heading = element("h3", { text: "A gravitational wave changes relative path length" });
  const explanation = element("p", {
    className: "muted",
    text: "The motion below is deliberately exaggerated. Real strain is tiny; the mirrors and beam endpoints move together here to show the changing paths. The output bar illustrates contrast, not calibrated optical power.",
  });
  const svg = svgElement("svg", { viewBox: "0 0 760 270", role: "img", "aria-label": "Schematic Michelson interferometer with two perpendicular arms" });
  const beam = svgElement("g", { stroke: "#c76700", "stroke-width": 8, fill: "none", "stroke-linecap": "round" });
  const horizontal = svgElement("line", { x1: 80, y1: 155, x2: 650, y2: 155 });
  const vertical = svgElement("line", { x1: 360, y1: 155, x2: 360, y2: 45 });
  beam.append(horizontal, vertical);
  const outputBeam = svgElement("line", { x1: 360, y1: 155, x2: 360, y2: 222, stroke: "#c76700", "stroke-width": 6, opacity: 0 });
  beam.append(outputBeam);
  const horizontalMirror = svgElement("rect", { x: 642, y: 119, width: 12, height: 72, rx: 4 });
  const verticalMirror = svgElement("rect", { x: 324, y: 38, width: 72, height: 12, rx: 4 });
  const optics = svgElement("g", { fill: "#fff", stroke: "#15213a", "stroke-width": 4 });
  optics.append(
    svgElement("circle", { cx: 360, cy: 155, r: 18 }),
    horizontalMirror,
    verticalMirror,
    svgElement("circle", { cx: 80, cy: 155, r: 24 }),
    svgElement("rect", { x: 349, y: 222, width: 22, height: 36, rx: 4 }),
  );
  const labels = [
    [80, 205, "laser"], [360, 195, "beam splitter"], [650, 105, "mirror"],
    [420, 42, "mirror"], [402, 252, "detector"],
  ];
  labels.forEach(([x, y, text]) => {
    const node = svgElement("text", { x, y, fill: "#15213a", "font-size": 17, "text-anchor": "middle" });
    node.textContent = text;
    svg.append(node);
  });
  svg.prepend(beam, optics);

  const label = element("label", { className: "control-label", text: "Exaggerated differential strain" });
  const slider = element("input", { attributes: { type: "range", min: -100, max: 100, value: 0, step: 1, "aria-label": "Exaggerated differential strain" } });
  const readout = element("output", { className: "control-output", text: "h = ΔL/L = 0 (illustrative)" });
  const interference = element("div", { className: "interference-meter" }, [
    element("span", { text: "dark output" }),
    element("div", { className: "interference-fill" }),
  ]);
  slider.addEventListener("input", () => {
    const amount = Number(slider.value);
    horizontal.setAttribute("x2", 650 + amount * 0.18);
    vertical.setAttribute("y2", 45 + amount * 0.12);
    horizontalMirror.setAttribute("x", 642 + amount * 0.18);
    verticalMirror.setAttribute("y", 38 + amount * 0.12);
    outputBeam.setAttribute("opacity", Math.abs(amount) / 100);
    readout.value = `h = ΔL/L = ${amount >= 0 ? "+" : ""}${(amount / 100).toFixed(2)} (illustrative)`;
    interference.querySelector(".interference-fill").style.width = `${Math.abs(amount)}%`;
    interference.querySelector("span").textContent = Math.abs(amount) < 4 ? "dark output" : "light reaches detector";
  });
  wrapper.append(heading, explanation, svg, element("div", { className: "control-stack" }, [label, slider, readout]), interference);
  return wrapper;
}


export function renderPurpose(root) {
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "First: what physical problem are we solving?" }),
    element("p", { className: "lede", text: "A gravitational wave stretches one effective optical path while compressing another. The detector reads the resulting interference change. Better designs can resolve smaller strain across more frequencies." }),
    evidenceBadge("schematic", "physical teaching diagram", "Arm motion is exaggerated and not to scale."),
    interferometerDemo(),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "h = ΔL / L" }),
      element("p", { text: "Learn2Design tunes an interferometer so its strain sensitivity is lower across 20–5000 Hz while constrained optical powers remain physically acceptable." }),
    ]),
    explanation(
      "Why the submission is an algorithm, not one parameter vector",
      "Because the evaluation topology is unseen. A parameter vector belongs to one graph; the submitted algorithm must produce a strong feasible vector for every new graph.",
    ),
    element("div", { className: "two-column" }, [
      element("section", { className: "concept-card" }, [
        element("h3", { text: "Physical task: design one detector" }),
        element("p", { text: "For a fixed optical graph, tune continuous parameters to lower broadband strain sensitivity without violating physical power thresholds." }),
      ]),
      element("section", { className: "concept-card" }, [
        element("h3", { text: "Meta-learning task: design a way of designing" }),
        element("p", { text: "Submit one algorithm that repeatedly learns good settings for unseen topologies under a four-hour wall-clock budget." }),
      ]),
    ]),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "The question behind the benchmark" }),
      element("p", { text: "Can an AI system discover a general strategy for scientific-instrument design that goes beyond a human-crafted design while remaining physically meaningful and experimentally constrained?" }),
    ]),
  ]));
}

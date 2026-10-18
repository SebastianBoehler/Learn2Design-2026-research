import { element, evidenceBadge } from "../components.js";
import { svgElement } from "../plots.js";
import { figure, text, opticalGraph, line, INK, TEAL, MUTED, AMBER } from "../story-figures.js";

const STEPS = [
  ["Change a setting", "Start with one instrument, and try new settings.", "The connections between the optical components are given. A search algorithm proposes values for their adjustable settings: for example, laser power or mirror reflectivity."],
  ["Simulate", "Ask what this candidate detector would do.", "A physics simulator predicts sensitivity across frequencies and optical power inside the instrument. Lower strain noise means a fainter gravitational-wave signal could be resolved."],
  ["Check the limits", "A promising sensitivity curve is only half the answer.", "Every constrained optical power must satisfy its limit. An invalid design cannot become the scored result, even when its predicted sensitivity looks excellent."],
  ["Keep a better design", "Remember the best valid candidate, then try again.", "If this candidate is feasible and improves the previous best loss, keep it. Otherwise retain the earlier design. Repeat until the time budget ends; return the best valid design found."],
];

function candidateFigure(step) {
  const svg = figure(STEPS[step][1], 660, 330);
  svg.append(opticalGraph(30, 12, 1.05), text("One candidate detector", 30, 285, { "font-weight": 600 }));
  if (step === 0) {
    svg.append(
      svgElement("circle", { cx: 53, cy: 143, r: 29, fill: "none", stroke: TEAL, "stroke-width": 2 }),
      svgElement("path", { d: "M 85 142 H 320 V 90 H 365", fill: "none", stroke: TEAL, "stroke-dasharray": "4 5" }),
      text("Try a different laser power", 350, 57, { "font-weight": 600 }),
      svgElement("circle", { cx: 465, cy: 154, r: 55, fill: "#e7f1ef", stroke: TEAL, "stroke-width": 2 }),
      line(465, 154, 494, 119, { stroke: TEAL, "stroke-width": 5 }),
      text("change a setting", 465, 244, { "text-anchor": "middle" }),
      text("keep the connections", 30, 309, { fill: MUTED }),
    );
  } else if (step === 1) {
    svg.append(line(295, 154, 338, 154, { stroke: TEAL }),
      text("Predicted strain noise", 360, 52, { "font-weight": 600 }),
      svgElement("path", { d: "M 365 76 V 220 H 625", fill: "none", stroke: MUTED }),
      svgElement("path", { d: "M 375 83 C 410 207 447 157 493 154 S 586 128 616 91", fill: "none", stroke: MUTED, "stroke-width": 2, "stroke-dasharray": "5 5" }),
      svgElement("path", { d: "M 375 104 C 410 221 448 185 493 183 S 586 156 616 113", fill: "none", stroke: TEAL, "stroke-width": 3 }),
      text("frequency →", 625, 248, { "text-anchor": "end", fill: MUTED }),
      text("candidate", 360, 285, { fill: TEAL }), text("reference (dashed)", 475, 285, { fill: MUTED }),
      text("lower noise is better", 360, 310, { fill: MUTED }));
  } else if (step === 2) {
    svg.append(text("Check every constrained port", 345, 52, { "font-weight": 600 }));
    [["Mirror power", 0.55], ["Uncoated port", 0.76], ["Detector power", 0.35]].forEach(([name, value], i) => {
      const y = 105 + i * 70;
      svg.append(text(name, 345, y - 12), line(345, y + 8, 594, y + 8, { stroke: "#d4d6cf", "stroke-width": 9 }),
        line(345, y + 8, 345 + 230 * value, y + 8, { stroke: TEAL, "stroke-width": 9 }),
        line(575, y - 3, 575, y + 20, { stroke: INK }), text("✓", 616, y + 13, { fill: TEAL }));
    });
    svg.append(text("Each bar must stay within its limit.", 345, 310, { fill: MUTED, "font-size": 16 }));
  } else {
    svg.append(text("Best valid design so far", 350, 52, { "font-weight": 600 }),
      svgElement("rect", { x: 358, y: 84, width: 255, height: 138, rx: 3, fill: "#e7f1ef", stroke: TEAL, "stroke-width": 2 }),
      text("✓  passes the power checks", 378, 130, { fill: TEAL }),
      text("↓  improves the saved loss", 378, 176, { fill: TEAL }),
      svgElement("path", { d: "M 480 235 V 265 H 310 V 155 H 283 M 292 147 L 283 155 L 292 163", fill: "none", stroke: AMBER, "stroke-width": 2 }),
      text("try the next candidate", 350, 310, { fill: AMBER }));
  }
  const left = svgElement("g", { class: "story-left" });
  const right = svgElement("g", { class: "story-right" });
  [...svg.children].forEach((node, index) => {
    const onLeft = index < 2 || (step === 0 && (index === 2 || index === 8));
    if ((step === 0 && index === 3) || (step === 1 && index === 2) || (step === 3 && index === 6)) node.classList.add("story-connector");
    (onLeft ? left : right).append(node);
  });
  svg.append(left, right);
  if (matchMedia("(max-width: 620px)").matches) svg.setAttribute("viewBox", "0 0 340 625");
  return svg;
}

export function renderOrientation(root) {
  let step = 0;
  const picture = element("div", { className: "story-picture" });
  const heading = element("h3");
  const description = element("p");
  const next = element("button", { className: "story-next", attributes: { type: "button" } });
  const buttons = STEPS.map(([name], i) => element("button", {
    attributes: { type: "button", "aria-label": `${i + 1}. ${name}` },
  }, [element("span", { text: `${i + 1}` }), element("strong", { text: name })]));
  const update = () => {
    picture.replaceChildren(candidateFigure(step));
    heading.textContent = STEPS[step][1];
    description.textContent = STEPS[step][2];
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", i === step));
    next.textContent = step === 3 ? "Back to the first step ↺" : `${STEPS[step + 1][0]} →`;
  };
  buttons.forEach((button, i) => button.addEventListener("click", () => { step = i; update(); }));
  next.addEventListener("click", () => { step = (step + 1) % STEPS.length; update(); });
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "How do you design a detector that can hear a fainter signal?" }),
    element("p", { className: "lede", text: "A gravitational-wave detector turns tiny changes in light’s travel paths into a signal. We want that signal to stand out from noise. The design problem is to find better instrument settings while keeping optical powers within their physical limits." }),
    element("p", { text: "Begin with one candidate detector. Follow one design attempt below; the same four actions repeat throughout the search." }),
    element("figure", { className: "design-story" }, [
      element("div", { className: "story-steps", attributes: { role: "group", "aria-label": "Follow one design attempt" } }, buttons),
      picture,
      element("div", { className: "story-explanation", attributes: { "aria-live": "polite" } }, [heading, description]),
      next,
      element("figcaption", { text: "Schematic walkthrough of an improving, feasible candidate. Curves and power bars illustrate the decisions; they are not measured simulator outputs." }),
    ]),
    element("p", { text: "Learn2Design asks us to submit the algorithm that performs this search. It gets four hours on each unseen detector topology, with roughly 200 adjustable parameters. The challenge is to discover useful designs repeatedly, across different instruments." }),
    evidenceBadge("schematic", "candidate design walkthrough"),
  ]));
  matchMedia("(max-width: 620px)").addEventListener("change", update);
  update();
}

import { element } from "./components.js";
import { coordinateStep } from "./coordinate-geometry.js";
import { svgElement } from "./plots.js";
import { figure, text, line, TEAL, MUTED, AMBER } from "./story-figures.js";

function coordinateFigure(edge) {
  const svg = figure("The same change in z produces less physical motion near the bound", 380, 245);
  const z = edge ? 4 : 0;
  const { theta, next } = coordinateStep(z);
  svg.append(text(`Internal coordinate: ${z} → ${z + 1}`, 20, 28, { "font-weight": 600 }),
    line(35, 69, 330, 69, { stroke: "#d7ddd7" }), line(85, 69, 235, 69, { stroke: TEAL, "stroke-width": 4 }),
    text("same Δz = +1", 160, 103, { "text-anchor": "middle", fill: TEAL }),
    text("Physical setting: sigmoid(z)", 20, 145, { "font-weight": 600 }),
    line(35, 183, 330, 183, { stroke: "#d7ddd7" }), line(330, 169, 330, 196, { stroke: AMBER, "stroke-width": 2 }),
    text("0", 35, 213), text("1 · bound", 330, 213, { "text-anchor": "end", fill: AMBER }),
    line(35 + theta * 295, 183, 35 + next * 295, 183, { stroke: TEAL, "stroke-width": 5 }));
  [theta, next].forEach((value, i) => svg.append(svgElement("circle", { cx: 35 + value * 295, cy: 183, r: 4, fill: i ? "white" : TEAL, stroke: TEAL, "stroke-width": 2 })));
  return { svg, caption: `A +1 change in z moves the normalized setting from ${theta.toFixed(4)} to ${next.toFixed(4)}: Δθ = ${(next - theta).toFixed(4)}. ${edge ? "The two markers nearly overlap because physical motion is compressed." : "Near the middle there is visibly more room to move."}` };
}

function corridorFigure(safe) {
  const svg = figure("Lower loss can lie outside the feasible corridor", 380, 260);
  svg.append(svgElement("rect", { x: 20, y: 30, width: 340, height: 185, fill: "#f6e8e1" }),
    svgElement("path", { d: "M 20 183 Q 170 195 360 83 L 360 127 Q 180 238 20 222 Z", fill: "#d5eae4" }),
    text("invalid power", 32, 56, { fill: AMBER }));
  [55, 35, 15].forEach((r) => svg.append(svgElement("ellipse", { cx: 277, cy: 82, rx: r, ry: r * .55, fill: "none", stroke: AMBER })));
  svg.append(text("lower loss", 277, 39, { fill: AMBER, "text-anchor": "middle" }),
    svgElement("circle", { cx: 106, cy: 191, r: 6, fill: TEAL }),
    svgElement("path", { d: safe ? "M 106 191 Q 182 181 265 143" : "M 106 191 L 245 99", fill: "none", stroke: safe ? TEAL : AMBER, "stroke-width": 4 }),
    svgElement("circle", { cx: safe ? 265 : 245, cy: safe ? 143 : 99, r: 6, fill: safe ? TEAL : AMBER }),
    text("start", 84, 242), text(safe ? "stay feasible" : "cross the constraint", 357, 242, { fill: safe ? TEAL : AMBER, "text-anchor": "end" }));
  return { svg, caption: safe ? "A route along the corridor preserves validity. It need not be the steepest descent direction." : "A tempting low point is useless for the archive when reaching it violates a physical power limit. Green is feasible; amber is invalid. This geometry is hypothetical." };
}

function study(title, copy, labels, draw) {
  let selected = 0;
  const picture = element("div");
  const caption = element("figcaption", { attributes: { "aria-live": "polite" } });
  const buttons = labels.map((label, i) => element("button", { text: label, attributes: { type: "button", "aria-pressed": i === 0 } }));
  const update = () => {
    const result = draw(selected === 1);
    picture.replaceChildren(result.svg); caption.textContent = result.caption;
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", selected === i));
  };
  buttons.forEach((button, i) => button.addEventListener("click", () => { selected = i; update(); }));
  update();
  return element("section", { className: "geometry-study" }, [element("h3", { text: title }), element("p", { text: copy }),
    element("figure", {}, [element("div", { className: "geometry-controls", attributes: { role: "group", "aria-label": title } }, buttons), picture, caption])]);
}

export function geometryStudies() {
  return element("div", { className: "geometry-studies" }, [
    study("1. The coordinate map changes how far a step travels", "The optimizer moves in an unbounded coordinate z. The sigmoid maps that move into a bounded physical setting. Near a bound, the map compresses movement; gradient clipping is a separate operation.", ["In the middle", "Near the bound"], coordinateFigure),
    study("2. Low loss and feasibility are different maps", "A thin feasible corridor is a landscape hypothesis, not a consequence of the sigmoid formula. Even if a valley is deep, the route into it may fail a power constraint.", ["Head toward the valley", "Follow the corridor"], corridorFigure),
    element("section", { className: "geometry-study" }, [
      element("h3", { text: "3. Give the search different ways to make progress" }),
      element("p", { text: "Local descent refines a promising region. A fresh start tries another basin. Returning to the archive recovers a known feasible design. These actions address different failures; the useful question is when to spend time on each." }),
      element("ol", { className: "task-sequence" }, [
        ["↓", "Refine", "Can nearby steps improve the current feasible design?"],
        ["↗", "Explore", "Is another region worth the cost of starting a new trajectory?"],
        ["↩", "Recover", "Should a wandering chain return to the best valid discovery?"],
      ].map(([symbol, title, copy]) => element("li", {}, [element("span", { className: "task-number", text: symbol }), element("div", {}, [element("h4", { text: title }), element("p", { text: copy })])]))),
      element("p", { text: "Parallelize complementary search roles is a hypothesis to evaluate under the same total clock. It is not evidence that adding more chains improves the score. The reset comparison later in this article makes the refine, explore, and recover choices visible on one 3D surface." }),
    ]),
  ]);
}

import { element, evidenceBadge, explanation, metric } from "../components.js";
import { analyticSurface, feasiblePoint } from "../optimizer.js";
import { svgElement } from "../plots.js";
import { updateState } from "../state.js";


const DOMAIN = 2.4;
const SIZE = 440;
const OFFSET = 40;

function project([x, y]) {
  return [OFFSET + ((x + DOMAIN) / (2 * DOMAIN)) * SIZE, OFFSET + ((DOMAIN - y) / (2 * DOMAIN)) * SIZE];
}

function color(value, min, max) {
  const t = (value - min) / (max - min);
  return `hsl(173 ${44 - t * 24}% ${78 - t * 56}%)`;
}

function searchPlane(current, archive, showTransit, origin) {
  const svg = svgElement("svg", { viewBox: "0 0 540 558", role: "img", "aria-label": "Schematic analytic loss plane with feasibility mask, current point, and feasible archive" });
  const pattern = svgElement("pattern", { id: "plane-infeasible", width: 10, height: 10, patternUnits: "userSpaceOnUse" });
  pattern.append(svgElement("path", { d: "M -2 2 L 2 -2 M 0 10 L 10 0 M 8 12 L 12 8", stroke: "#a02c25", "stroke-width": 1.2 }));
  const defs = svgElement("defs");
  defs.append(pattern);
  svg.append(defs);
  const cells = 32;
  const values = [];
  for (let row = 0; row < cells; row += 1) {
    for (let column = 0; column < cells; column += 1) {
      const x = -DOMAIN + ((column + 0.5) / cells) * 2 * DOMAIN;
      const y = DOMAIN - ((row + 0.5) / cells) * 2 * DOMAIN;
      values.push({ row, column, x, y, loss: analyticSurface(x, y), feasible: feasiblePoint(x, y) });
    }
  }
  const losses = values.map(({ loss }) => loss);
  const minimum = Math.min(...losses);
  const maximum = Math.max(...losses);
  const cellSize = SIZE / cells;
  values.forEach(({ row, column, loss, feasible }) => {
    svg.append(svgElement("rect", {
      x: OFFSET + column * cellSize,
      y: OFFSET + row * cellSize,
      width: cellSize + 0.3,
      height: cellSize + 0.3,
      fill: color(loss, minimum, maximum),
    }));
    if (!feasible) svg.append(svgElement("rect", { x: OFFSET + column * cellSize, y: OFFSET + row * cellSize,
      width: cellSize, height: cellSize, fill: "url(#plane-infeasible)" }));
  });
  svg.append(svgElement("rect", { x: OFFSET, y: OFFSET, width: SIZE, height: SIZE, fill: "none", stroke: "#15213a", "stroke-width": 3 }));
  const [cx, cy] = project(current);
  const [ax, ay] = project(archive);
  if (showTransit) {
    const proposal = project([1.65, 1.15]);
    const [ox, oy] = project(origin);
    svg.append(svgElement("path", { d: `M ${ox} ${oy} L ${proposal[0]} ${proposal[1]}`, fill: "none", stroke: "#fff", "stroke-width": 5, "stroke-dasharray": "8 6" }));
  }
  svg.append(
    svgElement("circle", { cx, cy, r: 10, fill: "#fff", stroke: "#15213a", "stroke-width": 4 }),
    svgElement("path", { d: `M ${ax} ${ay - 15} l 5 10 11 2 -8 8 2 11 -10 -5 -10 5 2 -11 -8 -8 11 -2 z`, fill: "#facc15", stroke: "#15213a", "stroke-width": 3 }),
  );
  [[OFFSET, 510, "−2.4"], [OFFSET + SIZE - 28, 510, "+2.4"], [8, OFFSET + 6, "+2.4"], [8, OFFSET + SIZE, "−2.4"]].forEach(([x, y, text]) => {
    const label = svgElement("text", { x, y, fill: "#5f6876", "font-size": 15 });
    label.textContent = text;
    svg.append(label);
  });
  [["u →", 265, 535], ["v ↑", 16, 270], [`Teaching loss: ${minimum.toFixed(1)} light → ${maximum.toFixed(1)} dark`, 265, 556]].forEach(([value, x, y]) => {
    const label = svgElement("text", { x, y, fill: "#5f625c", "font-size": 14, "text-anchor": "middle" });
    label.textContent = value;
    svg.append(label);
  });
  return svg;
}


export function renderSearchPlane(root, state) {
  const origin = [...state.currentPoint];
  let current = [...origin];
  let transited = false;
  const planeRoot = element("div", { className: "search-plane" });
  const pointMetric = metric("Current point", `(${current.map((v) => v.toFixed(2)).join(", ")})`);
  const archiveMetric = metric("Feasible archive", `(${state.archivePoint.map((v) => v.toFixed(2)).join(", ")})`, `teaching loss ${analyticSurface(...state.archivePoint).toFixed(2)}`);
  const feasibilityMetric = metric("Current feasibility", feasiblePoint(...current) ? "feasible" : "not feasible");
  const status = element("p", { className: "transit-status", text: "The white circle is the transient optimizer point; the star is protected memory." });
  const button = element("button", { className: "action-button", text: "Send a proposal through infeasible space" });
  const redraw = () => {
    planeRoot.replaceChildren(searchPlane(current, state.archivePoint, transited, origin));
    pointMetric.querySelector(".metric-value").textContent = `(${current.map((v) => v.toFixed(2)).join(", ")})`;
    const feasible = feasiblePoint(...current);
    feasibilityMetric.querySelector(".metric-value").textContent = feasible ? "feasible" : "not feasible";
    feasibilityMetric.classList.toggle("metric-bad", !feasible);
    updateState({ currentPoint: [...current], currentFeasible: feasible });
  };
  button.addEventListener("click", () => {
    transited = !transited;
    current = transited ? [1.65, 1.15] : [...origin];
    button.textContent = transited ? "Return to the fork state" : "Send a proposal through infeasible space";
    status.textContent = transited
      ? "The current point is infeasible, but the best-feasible archive is unchanged and remains scoreable."
      : "Returned to the shared fork state; the archive was never replaced.";
    redraw();
  });

  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "The trajectory may cross danger. The archive must not." }),
    element("p", { className: "lede", text: "This separate analytic example uses abstract coordinates u and v, rather than positions in the instrument. It is not a slice of measured UIFO data. It lets us separate the optimizer's transient current point from the best physically feasible point preserved for scoring." }),
    evidenceBadge("schematic", "concept_lab/teaching_model.py", "Analytic 2D construction; not measured UIFO geometry."),
    element("div", { className: "plane-layout" }, [
      element("section", { className: "interactive-panel" }, [planeRoot]),
      element("section", { className: "plane-explainer" }, [
        element("div", { className: "metric-grid one" }, [pointMetric, feasibilityMetric, archiveMetric]),
        element("div", { className: "legend-list" }, [
          element("p", { text: "Color = analytic teaching loss" }),
          element("p", { text: "Hatched cells = physically infeasible" }),
          element("p", { text: "○ = transient current point" }),
          element("p", { text: "★ = best feasible archive" }),
        ]),
        button,
        status,
      ]),
    ]),
    explanation(
      "Why the search may cross an infeasible region",
      "A useful trajectory can pass through infeasible regions. The invariant is that an infeasible point never replaces the separate feasible archive.",
    ),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "archiveₜ₊₁ = better feasible(currentₜ₊₁, archiveₜ)" }),
      element("p", { text: "The actual UIFO problem has roughly 200 coordinates. This plane teaches state relationships only; sparse experiment checkpoints cannot justify reconstructing a measured high-dimensional landscape." }),
    ]),
  ]));
  redraw();
}

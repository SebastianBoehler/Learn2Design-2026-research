import { element } from "../components.js";
import { onFirstView, sweepSlider } from "../autoplay.js";
import { svgElement } from "../plots.js";
import { lossAtBudget, rankAtBudget } from "../clock-lookup.js";

const COLORS = { Native: "#5f625c", "Fixed + Adam": "#15213a", BASIN: "#006f68", QN: "#a02c25" };
const W = 330;
const H = 210;
const PAD = { l: 40, r: 10, t: 10, b: 28 };
const Y_MIN = -0.3;
const Y_MAX = 1.1;

const px = (t) => PAD.l + (t / 240) * (W - PAD.l - PAD.r);
const py = (v) => PAD.t + (1 - (Math.max(Y_MIN, Math.min(Y_MAX, v)) - Y_MIN) / (Y_MAX - Y_MIN)) * (H - PAD.t - PAD.b);

function stepPath(curve) {
  let d = "";
  curve.forEach(([t, loss], k) => {
    d += k ? `H${px(t).toFixed(1)}V${py(loss).toFixed(1)}` : `M${px(t).toFixed(1)} ${py(loss).toFixed(1)}`;
  });
  return `${d}H${px(240).toFixed(1)}`;
}

function panelFigure(title, curves, budget) {
  const svg = svgElement("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": `Best feasible loss against scored time, ${title}` });
  [0, 0.5, 1].forEach((v) => {
    svg.append(svgElement("line", { x1: PAD.l, x2: W - PAD.r, y1: py(v), y2: py(v), stroke: "#e2e3dd" }));
    const label = svgElement("text", { x: PAD.l - 6, y: py(v) + 4, "font-size": 10, fill: "#5f625c", "text-anchor": "end" });
    label.textContent = v.toFixed(1);
    svg.append(label);
  });
  [0, 60, 120, 180, 240].forEach((t) => {
    const label = svgElement("text", { x: px(t), y: H - 10, "font-size": 10, fill: "#5f625c", "text-anchor": "middle" });
    label.textContent = String(t);
    svg.append(label);
  });
  Object.entries(curves).forEach(([method, curve]) => {
    svg.append(svgElement("path", { d: stepPath(curve), fill: "none", stroke: COLORS[method], "stroke-width": 2 }));
  });
  svg.append(svgElement("line", { x1: px(budget), x2: px(budget), y1: PAD.t, y2: H - PAD.b, stroke: "#a66216", "stroke-width": 2, "stroke-dasharray": "5 3" }));
  const heading = svgElement("text", { x: PAD.l, y: 9, "font-size": 11, "font-weight": 700, fill: "#15213a" });
  heading.textContent = title;
  svg.append(heading);
  return svg;
}

function table(curves, budget) {
  const ranked = rankAtBudget(curves, budget);
  const rows = Object.keys(curves).map((method) => {
    const loss = lossAtBudget(curves[method], budget);
    const isBest = ranked.length && ranked[0][0] === method;
    return element("tr", {}, [
      element("td", { text: method }),
      element("td", { className: isBest ? "best" : "", text: loss === null ? "no feasible yet" : loss.toFixed(3) }),
    ]);
  });
  return element("table", { className: "clock-table" }, [
    element("thead", {}, element("tr", {}, [element("th", { text: "Method" }), element("th", { text: "Best feasible loss" })])),
    element("tbody", {}, rows),
  ]);
}

export function createClockExplorer(data) {
  const slider = element("input", { attributes: { type: "range", min: 1, max: 240, step: 1, value: 240, "aria-label": "Scored-time budget in minutes" } });
  const label = element("output", { className: "control-output" });
  const host = element("div", { className: "clock-grid" });
  const draw = () => {
    const budget = Number(slider.value);
    label.textContent = `budget = ${budget} min`;
    host.replaceChildren(...Object.entries(data.panels).map(([topology, curves]) =>
      element("div", {}, [panelFigure(`Topology ${topology}`, curves, budget), table(curves, budget)])));
  };
  slider.addEventListener("input", draw);
  draw();
  onFirstView(slider, () => sweepSlider(slider, [1, 240], 9000));
  return element("section", { className: "interactive-panel" }, [
    element("h3", { text: "Change the clock, change the winner" }),
    element("p", { className: "muted", text: "The score is the best feasible loss reached within the budget. Drag the budget and read each method's score off its measured curve. Lower is better; the best score at this budget is teal." }),
    element("div", { className: "control-stack" }, [element("label", { className: "control-label", text: "Scored-time budget" }), slider, label]),
    host,
    element("p", { className: "muted", text: `Measured four-hour curves for two topologies from the architecture comparison (not Round 3). One topology each, one seed: they show how ranking depends on the horizon, not a population ranking. Source: ${data.source}.` }),
  ]);
}

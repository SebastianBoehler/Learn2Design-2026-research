import { sigmoidMap, svgElement } from "./plots.js";

export function coordinateStep(z, delta = 1) {
  const theta = sigmoidMap(z);
  return { z, theta, next: sigmoidMap(z + delta), derivative: theta * (1 - theta) };
}

function text(value, x, y, attributes = {}) {
  const node = svgElement("text", { x, y, fill: "#5f625c", "font-size": 16, ...attributes });
  node.textContent = value;
  return node;
}

export function coordinateGeometry(z) {
  const { theta, next } = coordinateStep(z);
  const svg = svgElement("svg", { viewBox: "0 0 480 300", role: "img",
    "aria-label": `Sigmoid coordinate map. z ${z.toFixed(2)} maps to physical setting ${theta.toFixed(4)}. A step of plus one maps to ${next.toFixed(4)}.` });
  const x = (value) => 60 + (value + 8) / 17 * 370;
  const y = (value) => 230 - value * 170;
  const path = Array.from({ length: 171 }, (_, i) => {
    const value = -8 + i / 10;
    return `${i ? "L" : "M"}${x(value)} ${y(sigmoidMap(value))}`;
  }).join(" ");
  [0, 0.5, 1].forEach((value) => {
    svg.append(svgElement("line", { x1: 60, y1: y(value), x2: 430, y2: y(value), stroke: "#d4d6cf" }),
      text(String(value), 45, y(value) + 5, { "text-anchor": "end" }));
  });
  [-8, -4, 0, 4, 8].forEach((value) => svg.append(text(String(value), x(value), 251, { "text-anchor": "middle" })));
  svg.append(
    text("Physical setting θ = σ(z)", 60, 29, { fill: "#151714", "font-weight": 600 }),
    text("Optimizer coordinate z →", 430, 284, { "text-anchor": "end" }),
    svgElement("path", { d: path, fill: "none", stroke: "#006f68", "stroke-width": 3 }),
    svgElement("path", { d: `M ${x(z)} 230 V ${y(theta)} H 60`, fill: "none", stroke: "#006f68", "stroke-dasharray": "4 4" }),
    svgElement("path", { d: `M ${x(z)} ${y(theta)} H ${x(z + 1)} V ${y(next)}`, fill: "none", stroke: "#b56712", "stroke-width": 2 }),
    svgElement("circle", { cx: x(z + 1), cy: y(next), r: 5, fill: "#fff", stroke: "#b56712", "stroke-width": 2 }),
    svgElement("circle", { cx: x(z), cy: y(theta), r: 6, fill: "#006f68", stroke: "#fff", "stroke-width": 2 }),
  );
  return svg;
}

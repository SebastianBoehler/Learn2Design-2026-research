import { svgElement } from "./plots.js";

export const INK = "#151714";
export const TEAL = "#006f68";
export const MUTED = "#69716b";
export const AMBER = "#a66216";

export function text(value, x, y, attributes = {}) {
  const node = svgElement("text", { x, y, fill: INK, "font-size": 17, ...attributes });
  node.textContent = value;
  return node;
}

export function figure(label, width = 660, height = 320) {
  return svgElement("svg", { viewBox: `0 0 ${width} ${height}`, role: "img", "aria-label": label });
}

export function line(x1, y1, x2, y2, attributes = {}) {
  return svgElement("line", { x1, y1, x2, y2, stroke: MUTED, "stroke-width": 2, ...attributes });
}

export function opticalGraph(x = 0, y = 0, scale = 1) {
  const group = svgElement("g", { transform: `translate(${x} ${y}) scale(${scale})` });
  group.append(
    svgElement("path", { d: "M 20 125 H 110 H 225 M 110 125 V 30 M 110 125 V 200", fill: "none", stroke: AMBER, "stroke-width": 4 }),
    svgElement("rect", { x: 8, y: 111, width: 28, height: 28, fill: "#fff", stroke: INK, "stroke-width": 2 }),
    svgElement("path", { d: "M 98 137 L 122 113", stroke: TEAL, "stroke-width": 6 }),
    line(225, 100, 225, 150, { stroke: INK, "stroke-width": 6 }),
    line(85, 30, 135, 30, { stroke: INK, "stroke-width": 6 }),
    svgElement("rect", { x: 97, y: 190, width: 26, height: 20, fill: TEAL }),
  );
  return group;
}

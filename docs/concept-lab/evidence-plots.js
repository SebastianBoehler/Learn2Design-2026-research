import { svgElement } from "./plots.js";


export function validateMeasuredDataset(dataset) {
  if (!dataset || dataset.evidence?.kind !== "measured") throw new Error("expected measured dataset");
  if (!Array.isArray(dataset.rows)) throw new Error("measured dataset rows are missing");
  return dataset;
}

export function buildDeltaSeries(rows, deltaKey) {
  return rows.map((row) => ({
    seed: row.topology_seed,
    delta: row[deltaKey],
    candidateWins: row[deltaKey] < 0,
  }));
}

export function buildForkSeries(rows) {
  return rows.map((row) => ({
    seed: row.topology_seed,
    continue: row.continue_loss,
    resetCurrent: row.current_reset_loss,
    reanchorArchive: row.archive_reset_loss,
  }));
}

function text(svg, x, y, value, attributes = {}) {
  const node = svgElement("text", { x, y, fill: "#5f6876", "font-size": 13, ...attributes });
  node.textContent = value;
  svg.append(node);
}

export function pairedDeltaPlot(rows, deltaKey = "delta") {
  const data = buildDeltaSeries(rows, deltaKey);
  const svg = svgElement("svg", { viewBox: "0 0 720 330", role: "img", "aria-label": "Topology-paired loss deltas; negative values favor the candidate" });
  const maxAbs = Math.max(...data.map(({ delta }) => Math.abs(delta)), 0.1);
  const center = 355;
  const scale = 285 / maxAbs;
  svg.append(svgElement("line", { x1: center, y1: 30, x2: center, y2: 290, stroke: "#15213a", "stroke-width": 2 }));
  data.forEach(({ seed, delta, candidateWins }, index) => {
    const y = 42 + index * 25;
    const width = Math.abs(delta) * scale;
    const x = delta < 0 ? center - width : center;
    svg.append(svgElement("rect", { x, y, width, height: 15, rx: 2, fill: candidateWins ? "#0f766e" : "#a7352b" }));
    text(svg, 22, y + 12, String(seed));
    text(svg, delta < 0 ? x - 8 : x + width + 8, y + 12, delta.toFixed(3), { "text-anchor": delta < 0 ? "end" : "start", fill: candidateWins ? "#0f766e" : "#a7352b" });
  });
  text(svg, center - 10, 315, "candidate better ←", { "text-anchor": "end", fill: "#0f766e", "font-weight": 700 });
  text(svg, center + 10, 315, "→ Adam better", { fill: "#a7352b", "font-weight": 700 });
  return svg;
}

export function forkBarPlot(rows) {
  const data = buildForkSeries(rows);
  const svg = svgElement("svg", { viewBox: "0 0 720 340", role: "img", "aria-label": "Common-prefix losses for continuation, current reset, and archive reanchor" });
  const maxLoss = Math.max(...data.flatMap((row) => [row.continue, row.resetCurrent, row.reanchorArchive]));
  const colors = ["#15213a", "#285ea8", "#c76700"];
  const keys = ["continue", "resetCurrent", "reanchorArchive"];
  data.forEach((row, group) => {
    keys.forEach((key, index) => {
      const height = (row[key] / maxLoss) * 230;
      svg.append(svgElement("rect", { x: 90 + group * 145 + index * 34, y: 280 - height, width: 27, height, rx: 2, fill: colors[index] }));
    });
    text(svg, 124 + group * 145, 305, String(row.seed), { "text-anchor": "middle" });
  });
  svg.append(svgElement("line", { x1: 60, y1: 280, x2: 680, y2: 280, stroke: "#8b94a4" }));
  [[70, "continue", colors[0]], [270, "reset current", colors[1]], [490, "reanchor archive", colors[2]]].forEach(([x, label, colorValue]) => {
    svg.append(svgElement("rect", { x, y: 15, width: 18, height: 12, fill: colorValue }));
    text(svg, x + 25, 26, label);
  });
  text(svg, 22, 170, "lower loss is better", { transform: "rotate(-90 22 170)", "text-anchor": "middle" });
  return svg;
}

export function twoArmPlot(rows) {
  const svg = svgElement("svg", { viewBox: "0 0 720 340", role: "img", "aria-label": "EXP-055 archive versus continuation losses by topology" });
  const maxLoss = Math.max(...rows.flatMap((row) => [row.archive_loss, row.continue_loss]));
  rows.forEach((row, group) => {
    [[row.continue_loss, "#15213a"], [row.archive_loss, "#c76700"]].forEach(([loss, colorValue], index) => {
      const height = (loss / maxLoss) * 230;
      svg.append(svgElement("rect", { x: 80 + group * 100 + index * 32, y: 280 - height, width: 27, height, rx: 2, fill: colorValue }));
    });
    text(svg, 96 + group * 100, 305, String(row.topology_seed), { "text-anchor": "middle" });
  });
  svg.append(svgElement("line", { x1: 55, y1: 280, x2: 680, y2: 280, stroke: "#8b94a4" }));
  [[120, "continue", "#15213a"], [400, "archive reanchor", "#c76700"]].forEach(([x, label, colorValue]) => {
    svg.append(svgElement("rect", { x, y: 15, width: 18, height: 12, fill: colorValue }));
    text(svg, x + 25, 26, label);
  });
  return svg;
}

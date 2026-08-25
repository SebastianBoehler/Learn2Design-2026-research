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

export function buildMetaPolicySeries(rows) {
  return rows.map((row) => ({
    seed: row.topology_seed,
    descentAlignment: -row.raw_gradient_update_cosine,
    delta: row.delta,
    label: row.development_label,
  }));
}

export function describeMetaPolicySeries(rows) {
  const topology177 = rows.find((row) => row.topology_seed === 177);
  return [
    "EXP-065 paired rescue-versus-archive outcomes. Lower rescue-minus-archive delta favors rescue; the zero-alignment separator is posthoc.",
    ...buildMetaPolicySeries(rows).map(({ seed, descentAlignment, delta, label }) => (
      `Topology ${seed}: descent alignment ${descentAlignment.toFixed(6)}; rescue-minus-archive delta ${delta.toFixed(6)}; development label ${label}.`
    )),
    topology177 && (
      `Topology 177 retained ${topology177.prefix_feasible_eval_count} feasible prefix evaluations; `
      + `both tails retained that inherited prefix archive; the archive tail produced ${topology177.archive_feasible_eval_count}/${topology177.archive_eval_count} feasible evaluations, `
      + `and rescue produced ${topology177.rescue_feasible_eval_count}/${topology177.rescue_eval_count}.`
    ),
  ].filter(Boolean).join(" ");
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

export function metaPolicyPlot(rows) {
  const data = buildMetaPolicySeries(rows);
  const svg = svgElement("svg", {
    viewBox: "0 0 720 370",
    role: "img",
    "aria-labelledby": "exp065-meta-policy-title exp065-meta-policy-description",
  });
  const title = svgElement("title", { id: "exp065-meta-policy-title" });
  title.textContent = "EXP-065 paired rescue-minus-archive loss delta by descent alignment";
  const description = svgElement("desc", { id: "exp065-meta-policy-description" });
  description.textContent = describeMetaPolicySeries(rows);
  svg.append(title, description);
  const plot = { left: 92, top: 38, width: 570, height: 254 };
  const maxAlignment = Math.max(...data.map(({ descentAlignment }) => Math.abs(descentAlignment)), 0.1);
  const maxDelta = Math.max(...data.map(({ delta }) => Math.abs(delta)), 0.1);
  const zeroX = plot.left + plot.width / 2;
  const zeroY = plot.top + plot.height / 2;
  const x = (value) => zeroX + (value / maxAlignment) * (plot.width / 2);
  const y = (value) => zeroY - (value / maxDelta) * (plot.height / 2);

  svg.append(svgElement("line", { x1: plot.left, y1: zeroY, x2: plot.left + plot.width, y2: zeroY, stroke: "#15213a", "stroke-width": 2 }));
  svg.append(svgElement("line", { x1: zeroX, y1: plot.top, x2: zeroX, y2: plot.top + plot.height, stroke: "#15213a", "stroke-width": 2, "stroke-dasharray": "5 4" }));
  text(svg, zeroX + 8, plot.top + 14, "0 = posthoc separator", { fill: "#5f6876", "font-size": 12 });
  text(svg, plot.left - 10, zeroY + 4, "0", { "text-anchor": "end" });
  text(svg, zeroX + 6, plot.top + plot.height + 18, "0");

  data.forEach(({ seed, descentAlignment, delta, label }) => {
    const attributes = {
      fill: label === "role-prior-rescue" ? "#0f766e" : label === "archive-reset" ? "#a7352b" : "#5f6876",
      "aria-label": `Topology ${seed}: ${label}; descent alignment ${descentAlignment.toFixed(3)}; rescue minus archive delta ${delta.toFixed(3)}`,
    };
    if (label === "role-prior-rescue") svg.append(svgElement("circle", { cx: x(descentAlignment), cy: y(delta), r: 7, ...attributes }));
    else if (label === "archive-reset") svg.append(svgElement("rect", { x: x(descentAlignment) - 6, y: y(delta) - 6, width: 12, height: 12, rx: 2, ...attributes }));
    else svg.append(svgElement("path", { d: `M ${x(descentAlignment)} ${y(delta) - 8} L ${x(descentAlignment) + 8} ${y(delta)} L ${x(descentAlignment)} ${y(delta) + 8} L ${x(descentAlignment) - 8} ${y(delta)} Z`, ...attributes }));
    text(svg, x(descentAlignment) + 10, y(delta) - 9, String(seed), { fill: attributes.fill, "font-weight": 700 });
  });

  text(svg, plot.left + plot.width / 2, 350, "descent alignment (−raw gradient/update cosine)", { "text-anchor": "middle", fill: "#15213a", "font-weight": 700 });
  text(svg, 23, plot.top + plot.height / 2, "rescue − archive loss Δ (lower favors rescue)", { transform: `rotate(-90 23 ${plot.top + plot.height / 2})`, "text-anchor": "middle", fill: "#15213a", "font-weight": 700 });
  return svg;
}

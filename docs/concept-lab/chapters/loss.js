import { callout, element, evidenceBadge, metric } from "../components.js";
import { buildSensitivityExample, linePath, svgElement } from "../plots.js";
import { updateState } from "../state.js";


function curvePlot(example) {
  const width = 560;
  const height = 190;
  const x = example.frequencies.map(Math.log10);
  const reference = example.reference.map(Math.log10);
  const candidate = example.candidate.map(Math.log10);
  const yMin = Math.min(...reference, ...candidate);
  const yMax = Math.max(...reference, ...candidate);
  const bounds = { xMin: Math.min(...x), xMax: Math.max(...x), yMin, yMax, width, height };
  const svg = svgElement("svg", { viewBox: "0 0 640 255", role: "img", "aria-label": "Candidate and Voyager reference sensitivity curves" });
  const group = svgElement("g", { transform: "translate(56 24)" });
  group.append(
    svgElement("path", { d: linePath(x, reference, bounds), fill: "none", stroke: "#15213a", "stroke-width": 3 }),
    svgElement("path", { d: linePath(x, candidate, bounds), fill: "none", stroke: "#0f766e", "stroke-width": 4 }),
    svgElement("line", { x1: 0, y1: height, x2: width, y2: height, stroke: "#8b94a4" }),
    svgElement("line", { x1: 0, y1: 0, x2: 0, y2: height, stroke: "#8b94a4" }),
  );
  svg.append(group);
  [[56, 235, "20 Hz"], [588, 235, "5000 Hz"], [450, 18, "candidate", "#0f766e"], [545, 18, "reference", "#15213a"]].forEach(([xPos, yPos, label, color]) => {
    const text = svgElement("text", { x: xPos, y: yPos, fill: color ?? "#5f6876", "font-size": 14 });
    text.textContent = label;
    svg.append(text);
  });
  return svg;
}


function powerPlot(example) {
  const svg = svgElement("svg", { viewBox: "0 0 640 245", role: "img", "aria-label": "Power ratios relative to physical thresholds" });
  const barWidth = 31;
  example.powerRatios.forEach((ratio, index) => {
    const height = Math.min(ratio, 1.65) * 120;
    svg.append(svgElement("rect", { x: 54 + index * 42, y: 190 - height, width: barWidth, height, rx: 3, fill: ratio > 1 ? "#a7352b" : "#0f766e" }));
  });
  svg.append(svgElement("line", { x1: 45, y1: 70, x2: 605, y2: 70, stroke: "#15213a", "stroke-width": 2, "stroke-dasharray": "7 5" }));
  const threshold = svgElement("text", { x: 48, y: 59, fill: "#15213a", "font-size": 14 });
  threshold.textContent = "physical threshold = 1";
  svg.append(threshold);
  return svg;
}


function control(labelText, attributes) {
  const input = element("input", { attributes: { ...attributes, "aria-label": labelText } });
  return { input, row: element("label", { className: "control-row" }, [element("span", { text: labelText }), input]) };
}


export function renderLoss(root) {
  const overall = control("Overall log₁₀ sensitivity shift", { type: "range", min: -0.6, max: 0.6, step: 0.02, value: -0.18 });
  const violations = control("Number of power violations", { type: "range", min: 0, max: 6, step: 1, value: 1 });
  const severity = control("Violation severity", { type: "range", min: 1, max: 100, step: 1, value: 35 });
  const penaltySelect = element("select", { attributes: { "aria-label": "Numeric penalty function" } }, [
    ["squashed", "squashed ReLU (default)"], ["relu", "ReLU"], ["quadratic", "quadratic (illustrative)"], ["zero", "zero penalty"],
  ].map(([value, text]) => element("option", { text, attributes: { value } })));
  const total = metric("Total numeric loss", "—");
  const sensitivityMetric = metric("Sensitivity term", "—", "mean log₁₀ ratio");
  const penaltyMetric = metric("Power penalty", "—", "summed contributions");
  const feasibilityMetric = metric("Physical feasibility", "—", "independent flag");
  const curveRoot = element("div", { className: "plot-frame" });
  const powerRoot = element("div", { className: "plot-frame" });
  const archiveDecision = element("div", { className: "archive-decision", attributes: { role: "status" } });

  const update = () => {
    const example = buildSensitivityExample({
      overall: Number(overall.input.value),
      low: 0.08,
      mid: -0.04,
      high: 0.06,
      violationCount: Number(violations.input.value),
      violationSeverity: Number(severity.input.value) / 100,
      penaltyKind: penaltySelect.value,
    });
    total.querySelector(".metric-value").textContent = example.totalLoss.toFixed(3);
    sensitivityMetric.querySelector(".metric-value").textContent = example.sensitivityLoss.toFixed(3);
    penaltyMetric.querySelector(".metric-value").textContent = example.penalty.toFixed(3);
    feasibilityMetric.querySelector(".metric-value").textContent = example.feasible ? "feasible" : "not feasible";
    feasibilityMetric.classList.toggle("metric-bad", !example.feasible);
    curveRoot.replaceChildren(curvePlot(example));
    powerRoot.replaceChildren(powerPlot(example));
    archiveDecision.className = `archive-decision ${example.feasible ? "archive-eligible" : "archive-rejected"}`;
    archiveDecision.textContent = example.feasible
      ? "Eligible for the feasible archive if it improves the incumbent."
      : "Rejected by the feasible archive—even if its numeric loss looks attractive.";
    updateState({ currentFeasible: example.feasible });
  };
  [overall.input, violations.input, severity.input, penaltySelect].forEach((input) => input.addEventListener("input", update));

  root.replaceChildren(element("article", { className: "chapter" }, [
    element("div", { className: "chapter-kicker", text: "Chapter 3 · simulator output, loss, and feasibility" }),
    element("h2", { text: "A low number and a valid instrument are two different facts." }),
    element("p", { className: "lede", text: "The simulator returns a strain-sensitivity curve and constrained optical powers. The loss combines broadband sensitivity with a numeric penalty, while physical feasibility remains a separate boolean used by scoring." }),
    evidenceBadge("schematic", "analytic sensitivity explorer", "Curves teach the official decomposition; they are not an evaluated topology."),
    element("div", { className: "metric-grid four" }, [total, sensitivityMetric, penaltyMetric, feasibilityMetric]),
    element("div", { className: "loss-layout" }, [
      element("section", { className: "interactive-panel controls-panel" }, [
        element("h3", { text: "Change the candidate" }),
        overall.row, violations.row, severity.row,
        element("label", { className: "control-row" }, [element("span", { text: "Numeric penalty function" }), penaltySelect]),
        archiveDecision,
      ]),
      element("section", { className: "interactive-panel" }, [element("h3", { text: "Sensitivity over 20–5000 Hz" }), curveRoot]),
    ]),
    element("section", { className: "interactive-panel" }, [element("h3", { text: "Independent power checks" }), powerRoot]),
    callout(
      "Try it: choose zero penalty while one violation remains. Does feasibility change?",
      "No. The numeric total drops because the penalty is zero, but the physical flag remains false and the point cannot become the scored feasible incumbent.",
    ),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "loss = meanᶠ[log₁₀(Scandidate(f) / Sreference(f))] + Σᵢ penalty(powerᵢ / thresholdᵢ)" }),
      element("p", { className: "equation-sub", text: "feasible ⇔ every powerᵢ / thresholdᵢ ≤ 1" }),
      element("p", { text: "For each topology, scoring takes the minimum finite loss among physically feasible designs. The ten-topology score is then the arithmetic mean of those topology results." }),
    ]),
  ]));
  update();
}

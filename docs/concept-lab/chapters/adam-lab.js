import { element, metric } from "../components.js";
import { svgElement } from "../plots.js";
import { getTopology, surfaceHeight, topologyIds } from "../landscape-model.js";
import { attachCamera } from "../landscape-interaction.js";
import { onFirstView } from "../autoplay.js";
import { drawTerrainScene } from "../landscape-renderer.js";
import { LAB_DEFAULTS, runAdamLab, stepsToTarget } from "../adam-lab-model.js";

const CONTROLS = [
  { key: "learningRate", label: "Learning rate", min: 0.01, max: 0.4, step: 0.005, hint: "Size of each normalized step." },
  { key: "beta1", label: "β₁ (momentum memory)", min: 0, max: 0.99, step: 0.01, hint: "0 forgets the last gradient; near 1 averages many." },
  { key: "beta2", label: "β₂ (scale memory)", min: 0.9, max: 0.9999, step: 0.0001, hint: "How long gradient size is remembered." },
  { key: "clipNorm", label: "Gradient clip norm", min: 0.1, max: 3, step: 0.05, hint: "Caps the raw gradient before Adam sees it." },
  { key: "resetAt", label: "Reset at step (0 = never)", min: 0, max: 80, step: 1, hint: "Apply one reset at this step." },
];
const PRESETS = [
  ["Defaults", {}],
  ["Aggressive step", { learningRate: 0.4 }],
  ["Sluggish step", { learningRate: 0.02 }],
  ["No momentum", { beta1: 0 }],
  ["Reset to best at 40", { resetAt: 40, resetKind: "reanchor" }],
];

function lossPlot(result, params) {
  const W = 360;
  const H = 150;
  const svg = svgElement("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Loss at the current point and best feasible archive loss per step" });
  const losses = result.frames.flatMap((f) => [f.loss, f.archiveLoss]);
  const lo = Math.min(...losses) - 0.1;
  const hi = Math.min(Math.max(...losses), lo + 4) + 0.1;
  const px = (k) => 28 + (k / params.steps) * (W - 36);
  const py = (v) => 10 + (1 - (Math.max(lo, Math.min(hi, v)) - lo) / (hi - lo)) * (H - 30);
  const path = (pick) => result.frames.map((f, k) => `${k ? "L" : "M"}${px(k).toFixed(1)} ${py(pick(f)).toFixed(1)}`).join(" ");
  svg.append(
    svgElement("path", { d: path((f) => f.loss), fill: "none", stroke: "#8b8f87", "stroke-width": 1.5 }),
    svgElement("path", { d: path((f) => f.archiveLoss), fill: "none", stroke: "#006f68", "stroke-width": 2.5 }),
  );
  result.frames.forEach((f, k) => {
    if (f.reset) svg.append(svgElement("line", { x1: px(k), x2: px(k), y1: 8, y2: H - 18, stroke: "#a66216", "stroke-dasharray": "4 3" }));
  });
  [["step", W / 2, H - 4, "middle"]].forEach(([text, x, y, anchor]) => {
    const node = svgElement("text", { x, y, "font-size": 11, fill: "#5f625c", "text-anchor": anchor });
    node.textContent = "step  ·  grey: loss at point  ·  teal: best feasible so far  ·  dashed: reset";
    svg.append(node);
  });
  return svg;
}

export function createAdamLab() {
  const params = { ...LAB_DEFAULTS };
  let topology = topologyIds[0];
  const canvas = element("canvas", { className: "landscape-canvas", attributes: { role: "img", "aria-label": "Adam path on a 3D analytic teaching surface" } });
  const context = canvas.getContext("2d");
  if (!context) return element("p", { className: "notice notice-error", text: "The lab could not render: canvas is unavailable.", attributes: { role: "status" } });
  const lossHost = element("div");
  const metrics = element("div", { className: "metric-grid three" });
  const readout = element("p", { className: "lab-readout", attributes: { "aria-live": "polite" } });
  const outputs = {};
  let result = runAdamLab(topology, params);
  let step = params.steps;
  let map = false;
  let timer = null;
  const scrub = element("input", { attributes: { type: "range", min: 0, max: params.steps, step: 1, value: step, "aria-label": "Step of the run to show" } });
  const play = element("button", { className: "action-button", text: "Replay run", attributes: { type: "button" } });
  const view = element("button", { className: "action-button", text: "Contour view", attributes: { type: "button", "aria-pressed": "false" } });

  function paint() {
    const { width, height } = canvas.getBoundingClientRect();
    if (!width || !height) return;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * ratio);
    canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const project = drawTerrainScene(context, { topologyId: topology, width, height, map, ...camera });
    const at = (xy) => project({ x: xy[0], y: xy[1], z: surfaceHeight(topology, ...xy) + 0.06 });
    const shown = result.frames.slice(0, step + 1);
    context.beginPath();
    shown.map((f) => at(f.point)).forEach((q, i) => (i ? context.lineTo(q.x, q.y) : context.moveTo(q.x, q.y)));
    context.strokeStyle = "#ffcc80"; context.lineWidth = 2.5; context.stroke();
    shown.filter((f) => f.reset).forEach((f) => {
      const q = at(f.point);
      context.fillStyle = "#dbb6ff"; context.fillRect(q.x - 5, q.y - 5, 10, 10);
    });
    const start = at(shown[0].point);
    context.beginPath(); context.arc(start.x, start.y, 6, 0, 2 * Math.PI);
    context.strokeStyle = "#fff"; context.lineWidth = 2; context.stroke();
    const now = shown[shown.length - 1];
    const cur = at(now.point);
    context.beginPath(); context.arc(cur.x, cur.y, 5, 0, 2 * Math.PI);
    context.fillStyle = now.feasible ? "#ffcc80" : "#101b19"; context.fill(); context.strokeStyle = "#ffcc80"; context.stroke();
    const best = at(now.archive);
    context.beginPath(); context.moveTo(best.x, best.y - 8); context.lineTo(best.x + 8, best.y);
    context.lineTo(best.x, best.y + 8); context.lineTo(best.x - 8, best.y); context.closePath();
    context.fillStyle = "#fff2c7"; context.fill(); context.strokeStyle = "#101b19"; context.stroke();
    scrub.setAttribute("aria-valuetext", `Step ${step}, loss ${now.loss.toFixed(3)}, best feasible ${now.archiveLoss.toFixed(3)}`);
    canvas.setAttribute("aria-label", `${map ? "Contour map" : "3D surface"} of the teaching loss with the Adam path to step ${step}. Best feasible ${now.archiveLoss.toFixed(3)}.`);
  }
  const camera = attachCamera(canvas, paint, () => map);
  new ResizeObserver(paint).observe(canvas);
  const stop = () => { clearInterval(timer); timer = null; play.textContent = "Replay run"; };
  play.addEventListener("click", () => {
    if (timer) { stop(); return; }
    step = 0; play.textContent = "Pause";
    timer = setInterval(() => {
      step += 1; scrub.value = step; paint();
      if (step >= params.steps) stop();
    }, 60);
  });
  scrub.addEventListener("input", () => { stop(); step = Number(scrub.value); paint(); });
  view.addEventListener("click", () => {
    map = !map; view.textContent = map ? "3D view" : "Contour view"; view.setAttribute("aria-pressed", String(map));
    canvas.classList.toggle("is-map", map); paint();
  });

  const controls = CONTROLS.map((c) => {
    const input = element("input", { attributes: { type: "range", min: c.min, max: c.max, step: c.step, value: params[c.key], "aria-label": c.label } });
    const out = element("output", { className: "control-output" });
    outputs[c.key] = { input, out };
    input.addEventListener("input", () => { params[c.key] = Number(input.value); draw(); });
    return element("div", { className: "control-row" }, [
      element("span", { text: c.label }), input, out, element("small", { className: "muted", text: c.hint }),
    ]);
  });
  const kindToggle = element("select", { attributes: { "aria-label": "Kind of reset" } }, [
    element("option", { text: "Clear memory (keep point)", attributes: { value: "clear" } }),
    element("option", { text: "Return to best + clear", attributes: { value: "reanchor" } }),
  ]);
  kindToggle.addEventListener("change", () => { params.resetKind = kindToggle.value; draw(); });
  const topoToggle = element("select", { attributes: { "aria-label": "Schematic topology" } },
    topologyIds.map((id) => element("option", { text: getTopology(id).label, attributes: { value: id } })));
  topoToggle.addEventListener("change", () => { topology = topoToggle.value; draw(); });

  const presets = element("div", { className: "preset-row" }, PRESETS.map(([name, values]) => {
    const button = element("button", { className: "action-button", text: name, attributes: { type: "button" } });
    button.addEventListener("click", () => {
      Object.assign(params, LAB_DEFAULTS, values);
      kindToggle.value = params.resetKind;
      Object.entries(outputs).forEach(([key, { input }]) => { input.value = params[key]; });
      draw();
    });
    return button;
  }));

  let started = false;
  let replayTimer = 0;
  function draw() {
    stop();
    clearTimeout(replayTimer);
    result = runAdamLab(topology, params);
    step = params.steps;
    scrub.value = step;
    const base = runAdamLab(topology, LAB_DEFAULTS);
    Object.entries(outputs).forEach(([key, { out }]) => { out.textContent = key === "resetAt" && !params[key] ? "off" : String(Number(params[key].toFixed(4))); });
    paint();
    if (started) replayTimer = setTimeout(() => play.click(), 450);
    lossHost.replaceChildren(lossPlot(result, params));
    const target = base.bestLoss + 0.05;
    const here = stepsToTarget(result, target);
    const ref = stepsToTarget(base, target);
    const show = (n) => (n === null ? "not reached" : `step ${n}`);
    metrics.replaceChildren(
      metric("Best feasible loss", result.bestLoss.toFixed(3), `defaults: ${base.bestLoss.toFixed(3)}`),
      metric("Reaches the defaults' result", show(here), `defaults: ${show(ref)} (within 0.05)`),
      metric("Path length", result.pathLength.toFixed(1), `defaults: ${base.pathLength.toFixed(1)}`),
    );
    if (here === null) readout.textContent = "This setting never gets within 0.05 of the defaults' best feasible loss in 90 steps.";
    else if (here === ref) readout.textContent = "Reaches the defaults' result at the same step. Many settings do on this easy toy surface; real topologies are far harder.";
    else readout.textContent = `${here < ref ? "Faster" : "Slower"} than the defaults by ${Math.abs(here - ref)} steps on this toy surface. It says nothing about real topologies.`;
  }

  const panel = element("section", { className: "interactive-panel adam-lab" }, [
    element("h3", { text: "Change a setting and watch the same search respond" }),
    element("p", { className: "muted", text: "One Adam run of 90 steps from the white ring on a 3D analytic teaching surface. Drag to turn it. Dot: the current point. Diamond: best feasible design kept. Hatched terrain is infeasible; purple squares mark a reset. Everything recomputes as you move a control." }),
    presets,
    element("div", { className: "lab-grid" }, [
      element("div", { className: "lab-controls" }, [
        element("label", { className: "control-row" }, [element("span", { text: "Surface" }), topoToggle]),
        ...controls,
        element("label", { className: "control-row" }, [element("span", { text: "Kind of reset" }), kindToggle]),
      ]),
      element("div", { className: "lab-plots" }, [
        canvas,
        element("p", { className: "landscape-gesture", text: "Drag to turn and tilt · arrow keys also work" }),
        element("div", { className: "preset-row" }, [view, play]),
        element("label", { className: "control-row" }, [element("span", { text: "Scrub the run" }), scrub]),
        lossHost,
      ]),
    ]),
    metrics,
    readout,
  ]);
  draw();
  onFirstView(canvas, () => { started = true; play.click(); });
  return panel;
}

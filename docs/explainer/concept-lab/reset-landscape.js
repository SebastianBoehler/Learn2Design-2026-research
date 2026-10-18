import { element } from "./components.js";
import { onFirstView, sweepSlider } from "./autoplay.js";
import { attachCamera } from "./landscape-interaction.js";
import { drawTerrainScene } from "./landscape-renderer.js";
import { surfaceHeight, isFeasible } from "./landscape-model.js";
import { resetComparison, RESET_STEPS } from "./reset-model.js";

export function createResetLandscape() {
  let topologyId = "topology-a";
  let comparison = resetComparison(topologyId);
  let selected = 0;
  let step = 0;
  const canvas = element("canvas", { className: "landscape-canvas", attributes: { role: "img", "aria-label": "Reset comparison on a three-dimensional teaching loss surface" } });
  const context = canvas.getContext("2d");
  if (!context) return element("p", { text: "The reset landscape could not render: canvas is unavailable.", attributes: { role: "status" } });
  const description = element("p", { attributes: { "aria-live": "polite" } });
  const readout = element("output");
  const stateCopy = element("p", { className: "reset-state" });
  const slider = element("input", { attributes: { type: "range", min: 0, max: RESET_STEPS, value: step, step: 1, "aria-label": "Steps after reset" } });
  const buttons = comparison.arms.map((arm, index) => element("button", { text: arm.title, attributes: { type: "button", "aria-pressed": index === 0 } }));
  const topologies = ["A", "B"].map((name, i) => element("button", { text: `Reset landscape ${name}`, attributes: { type: "button", "aria-pressed": i === 0 } }));

  function paint() {
    const { width, height } = canvas.getBoundingClientRect();
    if (!width || !height) return;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(width * ratio); canvas.height = Math.round(height * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const project = drawTerrainScene(context, { topologyId, width, height, ...camera });
    const point = (xy) => project({ x: xy[0], y: xy[1], z: surfaceHeight(topologyId, ...xy) + 0.06 });
    const path = (coordinates, color, dash = []) => {
      context.beginPath();
      coordinates.map(point).forEach((p, i) => i ? context.lineTo(p.x, p.y) : context.moveTo(p.x, p.y));
      context.strokeStyle = color; context.lineWidth = 2.5; context.setLineDash(dash); context.stroke(); context.setLineDash([]);
    };
    // Draw other arms quietly first, selected arm last, so comparison stays legible.
    const order = comparison.arms.map((_, i) => i).filter((i) => i !== selected).concat(selected);
    order.forEach((index) => {
      const arm = comparison.arms[index];
      const color = arm.color + (index === selected ? "" : "38");
      if (index > 1) path([comparison.checkpoint.current, arm.frames[0].current], color, [5, 6]);
      path(arm.frames.slice(0, step + 1).map((frame) => frame.current), color);
    });
    end.textContent = step ? "Back to the fork" : "See 45 steps later";
    const arm = comparison.arms[selected];
    const state = arm.frames[step];
    const start = point(comparison.checkpoint.current);
    context.beginPath(); context.arc(start.x, start.y, 6, 0, 2 * Math.PI);
    context.strokeStyle = "#fff"; context.lineWidth = 2; context.stroke();
    const current = point(state.current);
    context.beginPath(); context.arc(current.x, current.y, 5, 0, 2 * Math.PI);
    context.fillStyle = isFeasible(topologyId, ...state.current) ? arm.color : "#101b19"; context.fill();
    context.strokeStyle = arm.color; context.stroke();
    const best = point(state.archive);
    context.beginPath(); context.moveTo(best.x, best.y - 8); context.lineTo(best.x + 8, best.y);
    context.lineTo(best.x, best.y + 8); context.lineTo(best.x - 8, best.y); context.closePath();
    context.fillStyle = "#fff2c7"; context.fill(); context.strokeStyle = "#101b19"; context.stroke();
    const valid = isFeasible(topologyId, ...state.current);
    readout.textContent = `Step ${step} of ${RESET_STEPS} · current ${surfaceHeight(topologyId, ...state.current).toFixed(3)} (${valid ? "feasible" : "invalid"}) · best feasible ${state.archiveLoss.toFixed(3)}`;
    slider.setAttribute("aria-valuetext", readout.textContent);
    stateCopy.textContent = `At the fork: ${selected === 0 ? "keep" : "clear"} m, v, t · ${selected < 2 ? "keep current position" : selected === 2 ? "copy saved best position" : "use a fresh position"} · preserve the archive`;
    canvas.setAttribute("aria-label", `${arm.title}. ${readout.textContent}. Drag or use arrow keys to turn the surface. White ring: shared checkpoint. Diamond: this arm’s best feasible design.`);
  }
  const camera = attachCamera(canvas, paint);
  const update = () => { description.textContent = comparison.arms[selected].detail; paint(); };
  buttons.forEach((button, i) => button.addEventListener("click", () => {
    selected = i; buttons.forEach((item, j) => item.setAttribute("aria-pressed", i === j)); update();
  }));
  topologies.forEach((button, i) => button.addEventListener("click", () => {
    topologyId = i ? "topology-b" : "topology-a"; comparison = resetComparison(topologyId);
    topologies.forEach((item, j) => item.setAttribute("aria-pressed", i === j)); update();
  }));
  slider.addEventListener("input", () => { step = Number(slider.value); paint(); });
  const end = element("button", { text: "See 45 steps later", attributes: { type: "button" } });
  end.addEventListener("click", () => { step = step ? 0 : RESET_STEPS; slider.value = step; paint(); });
  const root = element("figure", { className: "landscape-experience reset-landscape" }, [
    element("div", { className: "landscape-heading" }, [element("strong", { text: "One checkpoint. Four possible futures." }), element("span", { text: "Choose an action, then move forward from the fork." })]),
    element("div", { className: "landscape-controls", attributes: { role: "group", "aria-label": "Reset comparison topology" } }, topologies),
    canvas,
    element("p", { className: "landscape-gesture", text: "Drag to turn and tilt · Arrow keys rotate · Home resets the view" }),
    element("div", { className: "landscape-controls", attributes: { role: "group", "aria-label": "Reset mechanism" } }, buttons),
    description, stateCopy,
    element("label", { text: "Steps after the fork" }, [slider]), readout,
    element("div", { className: "landscape-controls" }, [end]),
    element("figcaption", { text: "White ring = shared checkpoint; colored dot = current point; diamond = selected arm’s best feasible design. Hatching = invalid. All four arms take actual Adam steps on this analytic teaching surface, with gradients recomputed at their own positions. The checkpoint includes 22 steps of moment history and a feasible seed archive. The fresh start is a fixed illustrative draw. Paths are overlaid for readability; none is a UIFO result or a prediction of the winning reset strategy." }),
  ]);
  new ResizeObserver(paint).observe(canvas);
  update();
  onFirstView(canvas, () => sweepSlider(slider, [0, RESET_STEPS], 7000));
  return root;
}

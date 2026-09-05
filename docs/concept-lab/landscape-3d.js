import { element } from "./components.js";
import { drawLandscape } from "./landscape-renderer.js";
import { getTopology, topologyIds, REPLAY_STEPS, replayStep } from "./landscape-model.js";

export { buildSurfaceMesh } from "./landscape-renderer.js";

function stageAt(progress) {
  if (progress < 0.12) return ["Different starts, one fixed graph", "Eight illustrative paths begin at different settings. A feasible seed design initializes the archive."];
  if (progress < 0.58) return ["A low valley can still be invalid", "Hatched territory fails the physical check. Hollow dots cannot replace the feasible archive, whatever their loss."];
  if (progress < 0.66) return ["Reanchor to a recorded design", "The dashed jump returns one chain to the best feasible point recorded before the jump. It is a state change, not a gradient step."];
  return ["Keep the best valid discovery", "The diamond retains the lowest feasible loss recorded so far, even when a current point moves uphill or becomes invalid."];
}

export function createLandscapeExperience() {
  let topologyId = topologyIds[0];
  let progress = 0.43;
  let yaw = -0.68;
  let map = false;
  let running = false;
  let token = 0;
  const canvas = element("canvas", {
    className: "landscape-canvas",
    attributes: { role: "img", "aria-label": "Schematic loss surface over two abstract design coordinates u and v. Hatched region is infeasible; diamond is the best feasible archive." },
  });
  const context = canvas.getContext("2d");
  if (!context) return element("p", { className: "notice notice-error", attributes: { role: "status" },
    text: "The landscape could not render: this browser did not provide a 2D canvas context." });
  const title = element("strong");
  const summary = element("span");
  const stageTitle = element("strong");
  const stageCopy = element("span");
  const archiveCopy = element("output", { attributes: { "aria-live": "off" } });
  const position = element("output", { attributes: { "aria-live": "off" } });
  const timeline = element("input", { attributes: { type: "range", min: 0, max: REPLAY_STEPS,
    step: 1, value: progress * REPLAY_STEPS, "aria-label": "Search progress" } });
  const rotation = element("input", { attributes: { type: "range", min: -120, max: 30,
    value: -39, step: 1, "aria-label": "Rotate loss surface" } });
  const play = element("button", { text: "Play search", attributes: { type: "button" } });
  const reset = element("button", { text: "Start over", attributes: { type: "button" } });
  const topologyButtons = topologyIds.map((id, index) => element("button", {
    text: `Topology ${index ? "B" : "A"}`, attributes: { type: "button", "aria-pressed": id === topologyId },
  }));
  const views = ["3D surface", "Contour map"].map((text, index) => element("button", {
    text, attributes: { type: "button", "aria-pressed": index === 0 },
  }));

  function paint() {
    const { width, height } = canvas.getBoundingClientRect();
    if (!width || !height) return;
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const pixelWidth = Math.round(width * ratio);
    const pixelHeight = Math.round(height * ratio);
    if (canvas.width !== pixelWidth || canvas.height !== pixelHeight) {
      canvas.width = pixelWidth;
      canvas.height = pixelHeight;
    }
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const archive = drawLandscape(context, { topologyId, progress, width, height, yaw, map });
    title.textContent = getTopology(topologyId).label;
    summary.textContent = getTopology(topologyId).summary;
    const [heading, copy] = stageAt(progress);
    stageTitle.textContent = heading;
    stageCopy.textContent = copy;
    archiveCopy.textContent = `Best feasible: ${archive.loss.toFixed(3)}`;
    position.textContent = `${Math.floor(progress * 100)}% of illustration`;
    timeline.value = replayStep(progress);
    timeline.setAttribute("aria-valuetext", `${position.textContent}. ${heading}. ${archiveCopy.textContent}`);
    canvas.setAttribute("aria-label", `${map ? "Contour map" : "3D loss surface"} over abstract coordinates u and v. ${summary.textContent} ${copy} ${archiveCopy.textContent}.`);
  }

  function stop() {
    running = false;
    token += 1;
    play.textContent = "Play search";
  }

  play.addEventListener("click", () => {
    if (running) { stop(); return; }
    if (progress >= 1) progress = 0;
    running = true;
    play.textContent = "Pause search";
    const startProgress = progress;
    const startedAt = performance.now();
    const runToken = ++token;
    const tick = (time) => {
      if (runToken !== token) return;
      progress = Math.min(1, startProgress + (time - startedAt) / 18000);
      paint();
      if (progress < 1) requestAnimationFrame(tick);
      else stop();
    };
    requestAnimationFrame(tick);
  });
  timeline.addEventListener("input", () => { stop(); progress = Number(timeline.value) / REPLAY_STEPS; paint(); });
  rotation.addEventListener("input", () => { yaw = Number(rotation.value) * Math.PI / 180; paint(); });
  reset.addEventListener("click", () => { stop(); progress = 0; paint(); });
  topologyButtons.forEach((button, index) => button.addEventListener("click", () => {
    stop();
    topologyId = topologyIds[index];
    topologyButtons.forEach((item, i) => item.setAttribute("aria-pressed", i === index));
    paint();
  }));
  views.forEach((button, index) => button.addEventListener("click", () => {
    map = index === 1;
    rotation.disabled = map;
    views.forEach((item, i) => item.setAttribute("aria-pressed", i === index));
    paint();
  }));
  document.addEventListener("visibilitychange", () => { if (document.hidden) stop(); });
  // Start still, including for prefers-reduced-motion: reduce. Playback is explicit.
  const root = element("figure", { className: "landscape-experience" }, [
    element("div", { className: "landscape-heading" }, [title, summary]),
    element("div", { className: "landscape-toolbar" }, [
      element("div", { className: "landscape-controls", attributes: { role: "group", "aria-label": "Teaching topology" } }, topologyButtons),
      element("div", { className: "landscape-controls", attributes: { role: "group", "aria-label": "Landscape view" } }, views),
    ]),
    canvas,
    element("div", { className: "landscape-scale" }, [
      element("span", { text: "Teaching loss" }), element("i", { attributes: { "aria-hidden": "true" } }),
      element("span", { text: "−0.9 low → 2.5 high" }),
    ]),
    element("label", { className: "landscape-rotation", text: "Rotate the surface" }, [rotation]),
    element("div", { className: "landscape-readout" }, [element("div", {}, [stageTitle, stageCopy]), archiveCopy]),
    element("div", { className: "landscape-timeline" }, [
      element("label", { text: "Scrub the search" }, [timeline]), position,
      element("div", { className: "landscape-controls" }, [play, reset]),
    ]),
    element("div", { className: "landscape-legend" }, [
      element("span", { className: "legend-control", text: "Control start" }),
      element("span", { className: "legend-search", text: "Other starts" }),
      element("span", { className: "legend-infeasible", text: "Hatched = invalid" }),
      element("span", { className: "legend-archive", text: "Best feasible" }),
    ]),
    element("figcaption", { text: "u and v are abstract design coordinates, not positions in the detector. Both views show the same analytic surface; contour lines are 0.5 loss units apart. Paths are scripted illustrations, overlaid for legibility, not measured optimizer runs. The percentage is illustration progress, not the competition clock." }),
  ]);
  new ResizeObserver(paint).observe(canvas);
  return root;
}

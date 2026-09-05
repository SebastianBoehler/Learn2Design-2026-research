// Shared direct manipulation for the two teaching landscapes.
export function attachCamera(canvas, repaint, isMap = () => false) {
  const camera = { yaw: -0.68, pitch: 0.49 };
  let drag = null;
  canvas.tabIndex = 0;
  canvas.setAttribute("aria-keyshortcuts", "ArrowLeft ArrowRight ArrowUp ArrowDown Home");
  const move = (dx, dy) => {
    camera.yaw += dx * 0.009;
    camera.pitch = Math.max(0.2, Math.min(0.9, camera.pitch + dy * 0.006));
    repaint();
  };
  canvas.addEventListener("pointerdown", (event) => {
    if (isMap() || event.button !== 0) return;
    drag = { x: event.clientX, y: event.clientY, id: event.pointerId };
    canvas.setPointerCapture(event.pointerId);
    canvas.classList.add("is-dragging");
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!drag || drag.id !== event.pointerId) return;
    move(event.clientX - drag.x, event.clientY - drag.y);
    drag.x = event.clientX;
    drag.y = event.clientY;
  });
  const release = () => { drag = null; canvas.classList.remove("is-dragging"); };
  canvas.addEventListener("pointerup", release);
  canvas.addEventListener("lostpointercapture", release);
  canvas.addEventListener("pointercancel", release);
  canvas.addEventListener("keydown", (event) => {
    if (isMap()) return;
    const steps = { ArrowLeft: [-8, 0], ArrowRight: [8, 0], ArrowUp: [0, -8], ArrowDown: [0, 8] };
    if (event.key === "Home") { camera.yaw = -0.68; camera.pitch = 0.49; repaint(); }
    else if (steps[event.key]) move(...steps[event.key]);
    else return;
    event.preventDefault();
  });
  return camera;
}

// Eighteen seconds of search, then a two-second hold before a fresh replay.
export function loopProgress(elapsed) {
  return Math.min(1, (elapsed % 20000) / 18000);
}

export function attachLoop(canvas, play, update) {
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  let enabled = !preference.matches;
  let visible = false;
  let frame = 0;
  let elapsed = 0;
  let previous = null;
  const tick = (time) => {
    if (previous !== null) elapsed += time - previous;
    previous = time;
    update(loopProgress(elapsed));
    frame = requestAnimationFrame(tick);
  };
  const sync = () => {
    cancelAnimationFrame(frame);
    previous = null;
    play.textContent = enabled ? "Pause search" : "Play search";
    if (enabled && visible && !document.hidden) frame = requestAnimationFrame(tick);
  };
  play.addEventListener("click", () => { enabled = !enabled; sync(); });
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; sync(); }, { threshold: 0.1 }).observe(canvas);
  document.addEventListener("visibilitychange", sync);
  preference.addEventListener("change", () => { if (preference.matches) { enabled = false; sync(); } });
  sync();
  return {
    seek(progress) { elapsed = progress * 18000; enabled = false; sync(); update(progress); },
  };
}

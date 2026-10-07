// Gentle autoplay: start a demo the first time it scrolls into view, stop the moment the
// reader touches it, and do nothing under prefers-reduced-motion.
const reduced = () => matchMedia("(prefers-reduced-motion: reduce)").matches;

export function onFirstView(node, run, { threshold = 0.45, delay = 500 } = {}) {
  if (reduced()) return;
  const observer = new IntersectionObserver(([entry]) => {
    if (!entry.isIntersecting) return;
    observer.disconnect();
    setTimeout(run, delay);
  }, { threshold });
  observer.observe(node);
}

// Drive a range input through `keyframes` over `ms`, firing normal input events.
export function sweepSlider(input, keyframes, ms) {
  let frame = 0;
  let start = null;
  const cancel = () => {
    cancelAnimationFrame(frame);
    ["pointerdown", "keydown", "input"].forEach((name) => input.removeEventListener(name, onUser));
  };
  function onUser(event) { if (event.type !== "input" || event.isTrusted) cancel(); }
  ["pointerdown", "keydown", "input"].forEach((name) => input.addEventListener(name, onUser));
  const tick = (time) => {
    start ??= time;
    const t = Math.min(1, (time - start) / ms) * (keyframes.length - 1);
    const i = Math.min(Math.floor(t), keyframes.length - 2);
    const eased = (t - i) ** 2 * (3 - 2 * (t - i));
    const value = keyframes[i] + (keyframes[i + 1] - keyframes[i]) * eased;
    const step = Number(input.step) || 1;
    input.value = String(Math.round(value / step) * step);
    input.dispatchEvent(new Event("input", { bubbles: true }));
    if (t < keyframes.length - 1) frame = requestAnimationFrame(tick);
    else cancel();
  };
  frame = requestAnimationFrame(tick);
  return cancel;
}

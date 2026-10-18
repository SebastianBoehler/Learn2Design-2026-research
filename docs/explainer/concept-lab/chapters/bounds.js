import { element, evidenceBadge, explanation, metric } from "../components.js";
import { sigmoidMap } from "../plots.js";
import { coordinateGeometry, coordinateStep } from "../coordinate-geometry.js";
import { updateState } from "../state.js";
import { onFirstView, sweepSlider } from "../autoplay.js";


export function renderBounds(root, state) {
  const slider = element("input", { attributes: { type: "range", min: -8, max: 8, step: 0.05, value: state.coordinateZ, "aria-label": "Unbounded Adam coordinate z" } });
  const zMetric = metric("Adam coordinate", "z = 0", "unbounded");
  const thetaMetric = metric("Physical parameter", "θ = 0.500", "inside [0, 1]");
  const movementMetric = metric("Local movement", "dθ/dz = 0.250", "compression factor");
  const marker = element("span", { className: "bound-marker", attributes: { "aria-hidden": "true" } });
  const status = element("p", { className: "bound-status" });
  const geometry = element("div", { className: "coordinate-geometry" });
  const stepCopy = element("p", { className: "muted" });
  const update = () => {
    const z = Number(slider.value);
    const theta = sigmoidMap(z);
    const derivative = theta * (1 - theta);
    zMetric.querySelector(".metric-value").textContent = `z = ${z.toFixed(2)}`;
    thetaMetric.querySelector(".metric-value").textContent = `θ = ${theta.toFixed(4)}`;
    movementMetric.querySelector(".metric-value").textContent = `dθ/dz = ${derivative.toFixed(4)}`;
    geometry.replaceChildren(coordinateGeometry(z));
    stepCopy.textContent = `Filled dot: current setting. Open dot: after Δz = +1. The same optimizer step changes θ by ${(coordinateStep(z).next - theta).toFixed(4)} here. The amber horizontal segment is Δz; its vertical segment is the physical change Δθ.`;
    marker.style.left = `${theta * 100}%`;
    status.textContent = derivative < 0.02
      ? "Near a bound, a large optimizer-coordinate move becomes a tiny physical move."
      : "Near the middle, optimizer-coordinate changes produce larger physical movement.";
    updateState({ coordinateZ: z, physicalTheta: theta });
  };
  slider.addEventListener("input", update);
  onFirstView(slider, () => sweepSlider(slider, [0, 6, -6, 0], 8000));

  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "Adam searches an unbounded space. The instrument never leaves its box." }),
    element("p", { className: "lede", text: "The submitted optimizer stores coordinates z on the whole real line. A sigmoid maps each z into a valid physical interval before the simulator sees it." }),
    element("p", { text: "Here, latent coordinates means the optimizer’s internal z values. There is no learned encoder or lower-dimensional embedding. z and θ have the same number of coordinates; the map changes their scale. A loss plotted over z is L(G, map(z)), so its slopes can look different from a plot over physical θ even though both describe the same designs." }),
    evidenceBadge("schematic", "bounded-coordinate teaching model", "The [0, 1] interval is normalized."),
    element("section", { className: "interactive-panel" }, [
      element("label", { className: "control-label", text: "Move the unbounded coordinate z" }),
      slider,
      geometry,
      stepCopy,
      element("div", { className: "bound-track" }, [
        element("span", { text: "lower = 0" }),
        element("span", { text: "upper = 1" }),
        marker,
      ]),
      element("div", { className: "metric-grid" }, [zMetric, thetaMetric, movementMetric]),
      status,
    ]),
    explanation(
      "Box-valid does not mean physically feasible",
      "Box bounds make each parameter individually valid. Physical feasibility is a later coupled test on simulated optical powers.",
    ),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "θ = lower + (upper − lower) · σ(z)" }),
      element("p", { className: "equation-sub", text: "σ(z) = 1 / (1 + e⁻ᶻ)     and     dσ/dz = σ(z)(1 − σ(z))" }),
      element("p", { text: "This derivative is why physical movement compresses near either bound. The optimizer's base learning rate is therefore not a constant physical step length." }),
    ]),
  ]));
  update();
}

import { element, evidenceBadge, explanation, metric } from "../components.js";
import { adamStep, forkReset } from "../optimizer.js";
import { createStateOperators } from "./state-operators.js";
import { createAdamLab } from "./adam-lab.js";
import { onFirstView } from "../autoplay.js";


function snapshotFromState(state) {
  return {
    current: [...state.currentPoint],
    archive: [...state.archivePoint],
    archiveLoss: state.archiveLoss,
    firstMoment: [...state.firstMoment],
    secondMoment: [...state.secondMoment],
    step: state.adamStep,
  };
}

function vector(value) {
  return `[${value.map((item) => item.toFixed(3)).join(", ")}]`;
}

function stateCard(title, snapshot, result, tone) {
  return element("section", { className: `adam-card ${tone}` }, [
    element("h3", { text: title }),
    element("p", { className: "same-point", text: `same θ = ${vector(snapshot.current)}` }),
    element("dl", { className: "state-definition" }, [
      element("dt", { text: "first moment m" }), element("dd", { text: vector(snapshot.firstMoment) }),
      element("dt", { text: "second moment v" }), element("dd", { text: vector(snapshot.secondMoment) }),
      element("dt", { text: "counter t" }), element("dd", { text: String(snapshot.step) }),
      element("dt", { text: "next effective update" }), element("dd", { text: result ? vector(result.update) : "hidden until reveal" }),
    ]),
  ]);
}


export function renderAdam(root, state) {
  const snapshot = snapshotFromState(state);
  const reset = forkReset(snapshot, "reset-current");
  const gradient = [0.4, -0.1];
  const cards = element("div", { className: "adam-comparison" }, [
    stateCard("Continue full Adam state", snapshot, null, "full-state"),
    stateCard("Same point, reset Adam state", reset, null, "reset-state"),
  ]);
  const reveal = element("button", { className: "action-button", text: "Apply the same gradient to both states" });
  const diagnostics = element("div", { className: "metric-grid three" }, [
    metric("Raw gradient", vector(gradient)),
    metric("Clipped gradient", "hidden"),
    metric("Effective update", "depends on memory"),
  ]);
  reveal.addEventListener("click", () => {
    const fullResult = adamStep(snapshot, gradient);
    const resetResult = adamStep(reset, gradient);
    cards.replaceChildren(
      stateCard("Continue full Adam state", snapshot, fullResult, "full-state"),
      stateCard("Same point, reset Adam state", reset, resetResult, "reset-state"),
    );
    const values = diagnostics.querySelectorAll(".metric-value");
    values[1].textContent = vector(fullResult.clippedGradient);
    values[2].textContent = `${vector(fullResult.update)} vs ${vector(resetResult.update)}`;
    reveal.textContent = "Same θ, different next steps revealed";
    reveal.disabled = true;
  });

  onFirstView(reveal, () => { if (!reveal.disabled) reveal.click(); }, { delay: 1200 });
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "Resetting Adam changes the search—even when θ does not move." }),
    element("p", { className: "lede", text: "Adam does not choose its next step from the current parameters and gradient alone. Its first moment, second moment, and bias-correction counter are part of the causal search state." }),
    evidenceBadge("schematic", "browser optimizer.js", "Normalized two-coordinate Adam demonstration."),
    explanation(
      "The current point does not determine Adam's next step",
      "Only if their optimizer states also match. Different moment histories and counters transform the same raw gradient into different effective updates.",
    ),
    cards,
    reveal,
    diagnostics,
    createAdamLab(),
    createStateOperators(),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "mₜ = β₁mₜ₋₁ + (1−β₁)gₜ       vₜ = β₂vₜ₋₁ + (1−β₂)gₜ²" }),
      element("p", { className: "equation-sub", text: "updateₜ = learning_rate · m̂ₜ / (√v̂ₜ + ε)" }),
      element("p", { text: "The raw gradient may first be clipped. Bias correction uses t. The resulting update lives in z coordinates, and the sigmoid then compresses its physical effect near bounds." }),
    ]),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "Descent alignment" }),
      element("p", { text: "One useful diagnostic asks whether Adam's effective update points with the current negative gradient. Positive alignment means memory still supports local descent; weak or negative alignment suggests stale memory may be steering elsewhere. It is a signal, not a universal reset law." }),
    ]),
  ]));
}

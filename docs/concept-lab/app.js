import { element, evidenceBadge, unavailableEvidence } from "./components.js";
import { getState, subscribe, updateState, validateEvidenceBundle } from "./state.js";


let evidenceBundle = null;

function renderStateStrip(state) {
  const values = {
    Topology: state.selectedTopology,
    "Clock position": `${Math.round(state.clockFraction * 100)}%`,
    "Current feasible": state.currentFeasible ? "yes" : "no",
    "Archive loss": state.archiveLoss.toFixed(2),
    "Reset action": state.resetAction,
  };
  const root = document.querySelector("#state-values");
  root.replaceChildren(
    ...Object.entries(values).map(([label, value]) =>
      element("div", { className: "state-item" }, [
        element("span", { text: label }),
        element("strong", { text: String(value) }),
      ]),
    ),
  );
}

function renderOverview() {
  const root = document.querySelector("#chapter-root");
  const badge = evidenceBadge(
    "schematic",
    "concept_lab/teaching_model.py",
    "Conceptual sequence, not a measured trajectory.",
  );
  root.replaceChildren(
    element("article", { className: "chapter" }, [
      element("div", { className: "chapter-kicker", text: "Core loop · orientation" }),
      element("h2", { text: "What must one submitted algorithm learn to do?" }),
      element("p", {
        className: "lede",
        text: "It receives a detector topology it has never seen, tunes roughly 200 bounded physical parameters, and must preserve its best physically feasible design while a four-hour clock keeps moving.",
      }),
      badge,
      element("ol", { className: "loop-flow", attributes: { "aria-label": "Detector optimization loop" } }, [
        ["Fixed topology", "graph"],
        ["Bounded design", "θ = map(z)"],
        ["Simulator", "curve + powers"],
        ["Scored state", "loss + feasible?"],
        ["Optimizer", "point + memory"],
        ["Archive", "best feasible"],
      ].map(([label, detail]) => element("li", {}, [
        element("strong", { text: label }),
        element("span", { text: detail }),
      ]))),
      element("div", { className: "concept-grid" }, [
        element("section", { className: "concept-card" }, [
          element("span", { className: "concept-index", text: "01" }),
          element("h3", { text: "Understand the instrument" }),
          element("p", { text: "The graph fixes what optical components exist. Continuous values decide how that instrument behaves." }),
        ]),
        element("section", { className: "concept-card" }, [
          element("span", { className: "concept-index", text: "02" }),
          element("h3", { text: "Search without losing validity" }),
          element("p", { text: "Optimizer coordinates, physical bounds, numeric penalties, and physical feasibility are related but distinct." }),
        ]),
        element("section", { className: "concept-card" }, [
          element("span", { className: "concept-index", text: "03" }),
          element("h3", { text: "Decide when to reset" }),
          element("p", { text: "A reset changes the point, the optimizer memory, or both. The feasible archive remains protected." }),
        ]),
      ]),
    ]),
  );
}

async function loadEvidence() {
  const status = document.querySelector("#evidence-status");
  try {
    const response = await fetch("./data/evidence.json", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    evidenceBundle = validateEvidenceBundle(await response.json());
    updateState({ evidenceAvailable: true });
    status.replaceChildren(evidenceBadge("measured", "validated local evidence bundle"));
  } catch (error) {
    evidenceBundle = null;
    updateState({ evidenceAvailable: false });
    status.replaceChildren(unavailableEvidence(error.message));
  }
}

export function getEvidenceBundle() {
  return evidenceBundle;
}

function mount() {
  renderOverview();
  renderStateStrip(getState());
  subscribe(renderStateStrip);
  loadEvidence();
}

mount();

import { element, evidenceBadge, unavailableEvidence } from "./components.js";
import { getState, subscribe, updateState, validateEvidenceBundle } from "./state.js";
import { renderBounds } from "./chapters/bounds.js";
import { renderAdam } from "./chapters/adam.js";
import { renderEvidence } from "./chapters/evidence.js";
import { renderLoss } from "./chapters/loss.js";
import { renderPurpose } from "./chapters/purpose.js";
import { renderReconstruction } from "./chapters/reconstruct.js";
import { renderReset } from "./chapters/reset.js";
import { renderSearchPlane } from "./chapters/search-plane.js";
import { renderTopology } from "./chapters/topology.js";


let evidenceBundle = null;
const CHAPTERS = [
  { id: "overview", step: "Start", label: "Core-loop overview", render: renderOverview },
  { id: "purpose", step: "00", label: "Physical + meta purpose", render: renderPurpose },
  { id: "topology", step: "01", label: "Topology + parameters", render: renderTopology },
  { id: "bounds", step: "02", label: "Bounds + coordinates", render: renderBounds },
  { id: "loss", step: "03", label: "Loss + feasibility", render: renderLoss },
  { id: "search", step: "04", label: "Search plane + archive", render: renderSearchPlane },
  { id: "adam", step: "05", label: "Adam point + memory", render: renderAdam },
  { id: "reset", step: "06", label: "The reset fork", render: renderReset },
  { id: "evidence", step: "07", label: "Evidence + transfer", render: renderEvidence },
  { id: "reconstruct", step: "08", label: "Reconstruction check", render: renderReconstruction },
];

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

function renderOverview(root) {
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

function renderNavigation(activeId) {
  const root = document.querySelector("#chapter-navigation");
  root.replaceChildren(...CHAPTERS.map((chapter) => {
    const active = chapter.id === activeId;
    return element("a", {
      className: `chapter-link${active ? " active" : ""}`,
      attributes: { href: `#${chapter.id}`, ...(active ? { "aria-current": "page" } : {}) },
    }, [
      element("span", { text: chapter.step }),
      element("strong", { text: chapter.label }),
    ]);
  }));
}

function renderChapterActions(root, index) {
  const previous = CHAPTERS[index - 1];
  const next = CHAPTERS[index + 1];
  const actions = element("nav", { className: "chapter-actions", attributes: { "aria-label": "Chapter controls" } }, [
    previous ? element("a", { className: "chapter-button secondary", text: `← ${previous.label}`, attributes: { href: `#${previous.id}` } }) : element("span"),
    next ? element("a", { className: "chapter-button", text: `${next.label} →`, attributes: { href: `#${next.id}` } }) : element("span"),
  ]);
  root.querySelector("article")?.append(actions);
}

function renderCurrentChapter(focus = false) {
  const requested = window.location.hash.slice(1) || "overview";
  const index = Math.max(0, CHAPTERS.findIndex((chapter) => chapter.id === requested));
  const chapter = CHAPTERS[index];
  const root = document.querySelector("#chapter-root");
  updateState({ chapter: chapter.id });
  chapter.render(root, getState(), evidenceBundle);
  renderChapterActions(root, index);
  renderNavigation(chapter.id);
  document.title = `${chapter.label} · Learn2Design Concept Lab`;
  if (focus) root.focus({ preventScroll: true });
}

async function loadEvidence() {
  const status = document.querySelector("#evidence-status");
  try {
    const response = await fetch("./data/evidence.json", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    evidenceBundle = validateEvidenceBundle(await response.json());
    updateState({ evidenceAvailable: true });
    status.replaceChildren(evidenceBadge("measured", "validated local evidence bundle"));
    if (getState().chapter === "evidence") renderCurrentChapter();
  } catch (error) {
    evidenceBundle = null;
    updateState({ evidenceAvailable: false });
    status.replaceChildren(unavailableEvidence(error.message));
    if (getState().chapter === "evidence") renderCurrentChapter();
  }
}

export function getEvidenceBundle() {
  return evidenceBundle;
}

function mount() {
  renderCurrentChapter();
  renderStateStrip(getState());
  subscribe(renderStateStrip);
  loadEvidence();
  window.addEventListener("hashchange", () => renderCurrentChapter(true));
}

mount();

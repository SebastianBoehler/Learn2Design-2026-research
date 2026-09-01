import { element, evidenceBadge, unavailableEvidence } from "./components.js";
import { getState, updateState, validateEvidenceBundle } from "./state.js";
import { renderBounds } from "./chapters/bounds.js";
import { renderAdam } from "./chapters/adam.js";
import { renderEvidence } from "./chapters/evidence.js";
import { renderLoss } from "./chapters/loss.js";
import { renderMetaSearch } from "./chapters/meta-search.js";
import { renderPurpose } from "./chapters/purpose.js";
import { renderReconstruction } from "./chapters/reconstruct.js";
import { renderReset } from "./chapters/reset.js";
import { renderSearchPlane } from "./chapters/search-plane.js";
import { renderTopology } from "./chapters/topology.js";


let evidenceBundle = null;
const SECTIONS = [
  {
    id: "orientation", step: "1", label: "The complete problem", render: renderOrientation,
    bridge: "The loop begins with physics. Before discussing an optimizer, we need to know what the instrument measures and why one good parameter vector is not enough.",
  },
  {
    id: "purpose", step: "2", label: "Physical and meta objective", render: renderPurpose,
    bridge: "Generalization is possible only after we separate the instrument's fixed structure from the physical quantities the algorithm is allowed to tune.",
  },
  {
    id: "topology", step: "3", label: "Topology and parameters", render: renderTopology,
    bridge: "One fixed topology defines one inner search landscape. The competition then asks whether the same search rule works across a family of unseen landscapes.",
  },
  {
    id: "meta-search", step: "4", label: "One rule, many landscapes", render: renderMetaSearch,
    bridge: "Inside each landscape, every continuous setting still lives in a physical interval. The optimizer therefore needs coordinates it can update freely without sending invalid component values to the simulator.",
  },
  {
    id: "bounds", step: "5", label: "Bounds and coordinates", render: renderBounds,
    bridge: "Box-valid parameters are necessary, but they do not yet describe a valid detector. The simulator must evaluate both sensitivity and coupled physical constraints.",
  },
  {
    id: "loss", step: "6", label: "Loss and feasibility", render: renderLoss,
    bridge: "Once scoreability is separated from the transient numerical objective, the optimizer can explore risky regions while preserving a distinct feasible incumbent.",
  },
  {
    id: "search", step: "7", label: "Current point and archive", render: renderSearchPlane,
    bridge: "A search state contains more than its current parameters and archive. Adam also carries a history that changes how the next gradient becomes an update.",
  },
  {
    id: "adam", step: "8", label: "Adam as point plus memory", render: renderAdam,
    bridge: "This expanded notion of state makes a reset precise: we can keep or replace the point independently of keeping or clearing the optimizer's memory.",
  },
  {
    id: "reset", step: "9", label: "The exact reset fork", render: renderReset,
    bridge: "The schematic fork establishes what each action means. Paired experiments are then needed to determine what those actions actually caused on tested topologies.",
  },
  {
    id: "evidence", step: "10", label: "Evidence and transfer", render: renderEvidence,
    bridge: "The evidence supports a specific, bounded claim. The conclusion now assembles the physical model, search state, and empirical limits into one argument.",
  },
  { id: "reconstruct", step: "11", label: "Conclusion", render: renderReconstruction },
];

function renderOrientation(root) {
  const badge = evidenceBadge(
    "schematic",
    "concept_lab/teaching_model.py",
    "Conceptual sequence, not a measured trajectory.",
  );
  root.replaceChildren(
    element("article", { className: "chapter" }, [
      element("h2", { text: "The complete problem, from physical signal to optimizer decision" }),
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
          element("h3", { text: "Understand the instrument" }),
          element("p", { text: "The graph fixes what optical components exist. Continuous values decide how that instrument behaves." }),
        ]),
        element("section", { className: "concept-card" }, [
          element("h3", { text: "Search without losing validity" }),
          element("p", { text: "Optimizer coordinates, physical bounds, numeric penalties, and physical feasibility are related but distinct." }),
        ]),
        element("section", { className: "concept-card" }, [
          element("h3", { text: "Decide when to reset" }),
          element("p", { text: "A reset changes the point, the optimizer memory, or both. The feasible archive remains protected." }),
        ]),
      ]),
    ]),
  );
}

function renderNavigation() {
  const root = document.querySelector("#chapter-navigation");
  root.replaceChildren(...SECTIONS.map((section) =>
    element("a", {
      className: "chapter-link",
      attributes: { href: `#${section.id}`, "data-section": section.id },
    }, [
      element("span", { text: section.step }),
      element("strong", { text: section.label }),
    ]),
  ));
}

function renderSection(section) {
  const root = document.getElementById(section.id);
  section.render(root, getState(), evidenceBundle);
  const heading = root.querySelector("h2");
  if (heading) {
    heading.id = `${section.id}-title`;
    heading.textContent = `${section.step}. ${heading.textContent}`;
  }
  if (section.bridge) {
    root.querySelector(".chapter")?.append(
      element("p", { className: "section-bridge", text: section.bridge }),
    );
  }
}

function renderAllSections() {
  const article = document.querySelector("#article-root");
  const children = [];
  SECTIONS.forEach((section) => {
    children.push(element("section", {
      className: `article-section${section.id === "orientation" ? " orientation" : ""}`,
      attributes: { id: section.id, "aria-labelledby": `${section.id}-title` },
    }));
  });
  article.replaceChildren(...children);
  SECTIONS.forEach(renderSection);
}

async function loadEvidence() {
  const status = document.querySelector("#evidence-status");
  try {
    const response = await fetch("./data/evidence.json", { cache: "no-store" });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    evidenceBundle = validateEvidenceBundle(await response.json());
    updateState({ evidenceAvailable: true });
    const confirmation = evidenceBadge("measured", "validated local evidence bundle");
    confirmation.classList.add("evidence-confirmation");
    confirmation.textContent = "Measured evidence bundle validated.";
    status.replaceChildren(confirmation);
    renderSection(SECTIONS.find(({ id }) => id === "evidence"));
  } catch (error) {
    evidenceBundle = null;
    updateState({ evidenceAvailable: false });
    status.replaceChildren(unavailableEvidence(error.message));
    renderSection(SECTIONS.find(({ id }) => id === "evidence"));
  }
}

export function getEvidenceBundle() {
  return evidenceBundle;
}

function mount() {
  renderNavigation();
  renderAllSections();
  loadEvidence();
  const requested = window.location.hash.slice(1);
  if (requested) requestAnimationFrame(() => document.getElementById(requested)?.scrollIntoView());
}

mount();

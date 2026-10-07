import { element, evidenceBadge, unavailableEvidence } from "./components.js";
import { getState, updateState, validateEvidenceBundle } from "./state.js";
import { renderMeasured } from "./chapters/measured.js";
import { renderOrientation } from "./chapters/orientation.js";
import { renderBounds } from "./chapters/bounds.js";
import { renderAdam } from "./chapters/adam.js";
import { renderEvidence } from "./chapters/evidence.js";
import { renderLoss } from "./chapters/loss.js";
import { renderMetaSearch } from "./chapters/meta-search.js";
import { renderPurpose } from "./chapters/purpose.js";
import { renderReconstruction } from "./chapters/reconstruct.js";
import { renderReset } from "./chapters/reset.js";
import { renderRound3 } from "./chapters/round3.js";
import { renderSearchPlane } from "./chapters/search-plane.js";
import { renderTopology } from "./chapters/topology.js";


let evidenceBundle = null;
let anytimeData = null;
const SECTIONS = [
  {
    id: "orientation", step: "1", label: "One design attempt", render: renderOrientation,
    bridge: "What is the signal this instrument is trying to hear? Follow the light through a simple interferometer.",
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
    bridge: "The evidence supports a specific, bounded claim. The official Round 3 result tests how far that claim travels.",
  },
  {
    id: "round3", step: "11", label: "Official Round 3", render: renderRound3,
    bridge: "The bounded claim above now meets the official result. The replay below shows what one measured experiment actually saved.",
  },
  { id: "measured", step: "12", label: "Measured experiment replay", render: renderMeasured },
  { id: "reconstruct", step: "13", label: "Conclusion", render: renderReconstruction },
];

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
  section.render(root, getState(), evidenceBundle, anytimeData);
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

async function loadAnytime() {
  try {
    const response = await fetch("./data/anytime.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    anytimeData = await response.json();
  } catch {
    anytimeData = null;
  }
  renderSection(SECTIONS.find(({ id }) => id === "round3"));
}

export function getEvidenceBundle() {
  return evidenceBundle;
}

function mount() {
  renderNavigation();
  renderAllSections();
  loadEvidence();
  loadAnytime();
  const requested = window.location.hash.slice(1);
  if (requested) requestAnimationFrame(() => document.getElementById(requested)?.scrollIntoView());
}

mount();

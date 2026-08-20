import { element, evidenceBadge } from "../components.js";
import { adamStep, forkReset } from "../optimizer.js";
import { svgElement } from "../plots.js";
import { updateState } from "../state.js";


const ACTIONS = [
  { id: "continue", title: "Continue", detail: "Keep current θ and complete Adam state." },
  { id: "reset-current", title: "Reset at current", detail: "Keep current θ; set m, v, and t to zero." },
  { id: "reanchor-archive", title: "Reanchor + reset", detail: "Copy feasible archive θ; set m, v, and t to zero." },
];

function snapshotFromState(state) {
  return {
    current: [...state.currentPoint], archive: [...state.archivePoint], archiveLoss: state.archiveLoss,
    firstMoment: [...state.firstMoment], secondMoment: [...state.secondMoment], step: state.adamStep,
  };
}

function miniTrajectory(action, start, end, archive) {
  const svg = svgElement("svg", { viewBox: "0 0 220 145", role: "img", "aria-label": `${action} schematic trajectory` });
  const map = ([x, y]) => [110 + x * 42, 72 - y * 42];
  const [sx, sy] = map(start);
  const [ex, ey] = map(end);
  const [ax, ay] = map(archive);
  svg.append(
    svgElement("line", { x1: sx, y1: sy, x2: ex, y2: ey, stroke: "#0f766e", "stroke-width": 5, "stroke-linecap": "round" }),
    svgElement("circle", { cx: sx, cy: sy, r: 7, fill: "white", stroke: "#15213a", "stroke-width": 3 }),
    svgElement("circle", { cx: ex, cy: ey, r: 7, fill: "#0f766e" }),
    svgElement("path", { d: `M ${ax} ${ay - 9} l 3 6 7 1 -5 5 1 7 -6 -3 -6 3 1 -7 -5 -5 7 -1 z`, fill: "#facc15", stroke: "#15213a", "stroke-width": 2 }),
  );
  return svg;
}

function outcomeCard(action, snapshot) {
  const forked = forkReset(snapshot, action.id);
  const result = adamStep(forked, [0.4, -0.1]);
  return element("section", { className: "reset-outcome" }, [
    element("h3", { text: action.title }),
    miniTrajectory(action.title, forked.current, result.after.current, forked.archive),
    element("p", { text: `starts at (${forked.current.map((v) => v.toFixed(2)).join(", ")}) · t = ${forked.step}` }),
    element("p", { className: "archive-proof", text: `archive preserved at (${forked.archive.map((v) => v.toFixed(2)).join(", ")})` }),
  ]);
}


export function renderReset(root, state) {
  const snapshot = snapshotFromState(state);
  const choices = element("fieldset", { className: "reset-choices" }, [
    element("legend", { text: "Before revealing the fork, which action would you choose?" }),
    ...ACTIONS.map((action, index) => element("label", { className: "reset-choice" }, [
      element("input", { attributes: { type: "radio", name: "reset-prediction", value: action.id, ...(index === 0 ? { checked: "" } : {}) } }),
      element("span", {}, [element("strong", { text: action.title }), element("small", { text: action.detail })]),
    ])),
  ]);
  const reveal = element("button", { className: "action-button", text: "Commit prediction and reveal all three" });
  const outcomes = element("div", { className: "reset-outcomes", attributes: { "aria-live": "polite" } });
  reveal.addEventListener("click", () => {
    const selected = choices.querySelector("input:checked").value;
    updateState({ resetAction: selected });
    outcomes.replaceChildren(...ACTIONS.map((action) => outcomeCard(action, snapshot)));
    reveal.textContent = `Prediction recorded: ${ACTIONS.find((action) => action.id === selected).title}`;
    reveal.disabled = true;
    choices.disabled = true;
  });

  root.replaceChildren(element("article", { className: "chapter" }, [
    element("div", { className: "chapter-kicker", text: "Chapter 6 · the exact reset fork" }),
    element("h2", { text: "A reset is a precise state transition, not a vague restart." }),
    element("p", { className: "lede", text: "Freeze one common state, then change exactly one action. This isolates whether future progress came from retaining optimizer memory, clearing it, or returning to the best feasible point." }),
    evidenceBadge("schematic", "browser optimizer.js", "The trajectories are illustrative; the three state transitions are exact."),
    element("section", { className: "fork-invariant" }, [
      element("span", { text: "Shared before fork" }),
      element("strong", { text: `current θ + archive θ★ + gradient + Adam(m, v, t=${snapshot.step})` }),
    ]),
    choices,
    reveal,
    outcomes,
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "continue: (θ, m, v, t)      reset-current: (θ, 0, 0, 0)      reanchor: (θ★, 0, 0, 0)" }),
      element("p", { text: "Every arm keeps θ★ in the feasible archive. None is a random restart, a new initialization, or an orthogonal parameter kick." }),
    ]),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "There is no topology-independent winner assumed here." }),
      element("p", { text: "Different landscapes and search states can favor different actions. The next chapter asks what the paired experiments actually observed and what they do not prove." }),
    ]),
  ]));
}

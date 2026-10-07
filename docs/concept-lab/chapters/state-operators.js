import { element } from "../components.js";

// Which parts of the search state each intervention keeps (0) or replaces/clears (1).
// Mirrors technical_report/figures/tikz/fig-state-operators.tex; keep them in step.
const COMPONENTS = ["point θ", "Adam memory", "archive 𝒜", "clock t"];
const OPERATORS = [
  { name: "Continue", mask: [0, 0, 0, 0], formula: "(θ, m, v, t) → (θ, m, v, t)", note: "The control arm. Nothing is touched." },
  { name: "Reset memory", mask: [0, 1, 0, 0], formula: "(θ, m, v, t) → (θ, 0, 0, 0)", note: "Same point, no accumulated direction or scale estimate. The next step can still differ." },
  { name: "Re-anchor to archive, reset memory", mask: [1, 1, 0, 0], formula: "(θ, m, v, t) → (θ★, 0, 0, 0)", note: "Jump back to the best feasible point and clear memory. Revisiting a point does not guarantee new progress." },
  { name: "Fresh point, reset memory", mask: [1, 1, 0, 0], formula: "(θ, m, v, t) → (θ′, 0, 0, 0)", note: "Buy a different basin by abandoning the current trajectory. The archive keeps the best result safe." },
];
const CELL_LABEL = [["keep", "replace"], ["keep", "clear"], ["keep", "keep"], ["keep", "keep"]];

export function createStateOperators() {
  const detail = element("p", { className: "operator-detail" });
  const buttons = [];
  const rows = OPERATORS.map((operator, index) => {
    const button = element("button", { className: "operator-name", text: operator.name, attributes: { type: "button", "aria-pressed": "false" } });
    button.addEventListener("click", () => select(index));
    buttons.push(button);
    const cells = operator.mask.map((flag, column) => element("td", {
      className: flag ? "state-replace" : "state-keep",
      text: CELL_LABEL[column][flag],
    }));
    return element("tr", {}, [element("th", { attributes: { scope: "row" } }, button), ...cells]);
  });

  function select(index) {
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", String(i === index)));
    const operator = OPERATORS[index];
    detail.replaceChildren(
      element("code", { text: operator.formula }),
      document.createTextNode(` — ${operator.note}`),
    );
  }

  const table = element("table", { className: "operator-matrix" }, [
    element("caption", { text: "What each intervention does to the four parts of the search state" }),
    element("thead", {}, element("tr", {}, [
      element("th", { text: "Intervention" }),
      ...COMPONENTS.map((name) => element("th", { text: name })),
    ])),
    element("tbody", {}, rows),
  ]);
  select(1);
  return element("section", { className: "interactive-panel" }, [
    element("h3", { text: "A reset is an operator on part of the state" }),
    element("p", { className: "muted", text: "Pick an intervention. Teal parts survive; amber parts are cleared or replaced. No row touches the archive: it is the one component that must stay feasible." }),
    table,
    detail,
  ]);
}

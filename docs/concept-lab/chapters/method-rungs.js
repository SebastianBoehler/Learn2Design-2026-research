import { element } from "../components.js";

const RUNGS = ["Mechanism runs", "Search accepts it", "Incumbent improves", "Matched endpoint wins"];
// status: pass | fail | unknown ("not shown in the retained evidence we cite")
const METHODS = {
  "EXP051 reset (20 min)": [
    ["pass", "Reset and re-anchor arms execute."],
    ["unknown", "Not reported here."],
    ["pass", "Ten 20-minute pairs improve, mean 2.492913 to 1.577190."],
    ["unknown", "Horizon was 20 minutes; this is not four-hour evidence."],
  ],
  PBS: [
    ["pass", "Insertions run; renewal remains unexercised."],
    ["pass", "Accepts 32,267 / 27,302 merit moves."],
    ["unknown", "Not shown separately in the cited evidence."],
    ["fail", "Loses both selected full comparisons."],
  ],
  F5: [
    ["pass", "Verified insertions and continuation."],
    ["unknown", "Not reported here."],
    ["unknown", "Not reported here."],
    ["fail", "Loses matched contexts."],
  ],
  GADE: [
    ["pass", "Persistent trajectories exercised in remote qualification."],
    ["pass", "Children are admitted into the population."],
    ["fail", "No retained child best beats its preceding incumbent; S2/S3 return their initial donor, about 84% nonfinite update gradients."],
    ["fail", "S1/S2/S3 lose all three historical anchors."],
  ],
  "QN423 / QN424": [
    ["unknown", "Not reported here."],
    ["unknown", "Not reported here."],
    ["unknown", "Not reported here."],
    ["fail", "Lose to native by +0.310632 / +0.263554."],
  ],
};
const MARK = { pass: "✓", fail: "✗", unknown: "?" };

export function createMethodRungs() {
  const host = element("div", { className: "rung-grid", attributes: { "aria-live": "polite" } });
  const buttons = Object.keys(METHODS).map((name) => {
    const button = element("button", { className: "action-button", text: name, attributes: { type: "button", "aria-pressed": "false" } });
    button.addEventListener("click", () => select(name));
    return button;
  });
  function select(name) {
    buttons.forEach((b) => b.setAttribute("aria-pressed", String(b.textContent === name)));
    host.replaceChildren(...METHODS[name].map(([status, text], i) => element("div", { className: `rung ${status}` }, [
      element("span", { className: "mark", text: MARK[status] }),
      element("strong", { text: `${i + 1}. ${RUNGS[i]}` }),
      element("p", { text }),
    ])));
  }
  select("GADE");
  return element("section", { className: "interactive-panel" }, [
    element("h3", { text: "Pick a method and see which rungs it cleared" }),
    element("p", { className: "muted", text: "A dashed ? means the retained evidence we cite does not report that rung. It is not a pass." }),
    element("div", { className: "method-row" }, buttons),
    host,
  ]);
}

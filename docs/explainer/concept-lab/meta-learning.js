import { element } from "./components.js";

const APPROACHES = [
  ["Learn where to start", "A topology → an initial design", "Train an initializer to propose promising settings from a graph and its parameter metadata. A conventional optimizer then adapts those settings on the new instance.", "What transfers is an initialization rule. A single fixed parameter vector is generally unsuitable when topologies have different dimensions or parameter meanings.", "Initialization-based meta-learning is exemplified by MAML; applying that idea to varying optical graphs would require an appropriate shared representation.", "MAML · Finn et al., 2017", "https://proceedings.mlr.press/v70/finn17a.html"],
  ["Select a search method", "Graph + early observations → a method", "Fit a selector that chooses a search method or configuration using results from training topologies. Freeze the selector, then let it choose for an unseen topology using only information available at that time.", "What transfers is a decision rule over a portfolio. Running several starts alone is parallel multistart, not evidence that anything has been learned across tasks.", "This is an algorithm-selection route for this problem, not a claim that the submitted implementation contains a learned selector."],
  ["Learn the next decision", "Search history + time left → an action", "Train a controller to choose updates, step sizes, budget allocation, or reset actions from the current search history. Its training objective rewards the best feasible result reached within the budget.", "What transfers is search behavior. The controller’s weights stay fixed at evaluation; positions, moments, and the archive evolve separately on each new topology.", "Learned optimizers demonstrate the update-rule approach. A reset controller is a coarser possible action space for Learn2Design, not an established winner here.", "Learning to learn · Andrychowicz et al., 2016", "https://arxiv.org/abs/1606.04474"],
];

export function metaLearningApproaches() {
  let selected = 0;
  const content = element("div", { className: "meta-approach", attributes: { "aria-live": "polite" } });
  const buttons = APPROACHES.map(([title], i) => element("button", { text: title, attributes: { type: "button", "aria-pressed": i === 0 } }));
  const update = () => {
    const [, mapping, mechanism, transfer, limitation, title, url] = APPROACHES[selected];
    content.replaceChildren(element("p", { className: "meta-mapping", text: mapping }), element("p", { text: mechanism }), element("p", { text: transfer }), element("p", { className: "muted", text: limitation }));
    if (url) content.append(element("a", { text: title, attributes: { href: url } }));
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", selected === i));
  };
  buttons.forEach((button, i) => button.addEventListener("click", () => { selected = i; update(); }));
  update();
  return element("section", { className: "meta-learning-section" }, [
    element("h3", { text: "Learn a way to search, across a family of landscapes" }),
    element("p", { text: "Inside one topology, optimization changes detector settings to find a lower feasible loss. Across topologies, the outer problem changes the search rule itself: which rule repeatedly finds good designs before the clock runs out?" }),
    element("ol", { className: "task-sequence meta-transfer" }, [
      ["01", "Develop on training topologies", "Run a candidate rule on several known graphs. Each graph has its own parameters, landscape, and best feasible result."],
      ["02", "Improve one shared rule", "Use the across-topology results to fit or tune the rule. Reserve separate validation graphs for choosing among rule variants."],
      ["03", "Freeze it. Search unseen topologies.", "On a new graph, the rule gets observations as it searches. It must find a new design; it cannot read the hidden landscape in advance."],
    ].map(([n, title, copy]) => element("li", {}, [element("span", { className: "task-number", text: n }), element("div", {}, [element("h4", { text: title }), element("p", { text: copy })])]))),
    element("p", { text: "There are several places where learning could enter. Select an approach to see what information it consumes and what it produces." }),
    element("div", { className: "geometry-controls", attributes: { role: "group", "aria-label": "Meta-learning approaches" } }, buttons), content,
    element("p", { text: "Learning to optimize means fitting search behavior from tasks. Manually designing or tuning a strong algorithm also addresses the outer search problem, but is not automatically a learned optimizer. In every case, success means good best-feasible loss on unseen topologies—not a proof of finding every global minimum." }),
  ]);
}

import { element, evidenceBadge } from "../components.js";
import { getState, updateState } from "../state.js";


const PROMPTS = [
  ["purpose", "What is the physical design objective?", "Lower strain sensitivity over 20–5000 Hz while keeping the simulated optical powers physically feasible."],
  ["meta", "Why is this a meta-learning problem?", "The submission is an algorithm that must tune new topology graphs, not one parameter vector for one known detector."],
  ["bounds", "How do z and θ differ?", "Adam moves unbounded z; a sigmoid maps z into bounded physical θ, compressing physical movement near the bounds."],
  ["feasibility", "Why can low loss still be unscoreable?", "The numeric penalty and physical feasibility flag are separate. An infeasible point cannot replace the scored feasible archive."],
  ["memory", "What state does Adam carry beyond θ?", "First moment m, second moment v, and bias-correction counter t; they change the effective next update."],
  ["reset", "Name the three exact fork actions.", "Continue θ and full state; reset state at current θ; or reanchor at feasible archive θ★ and reset state."],
  ["evidence", "What do the measured runs establish—and not establish?", "They show topology-paired short-clock advantages and causal reset effects on tested graphs, not a guaranteed hidden-topology four-hour score."],
];


function promptCard([id, question], state) {
  const textarea = element("textarea", {
    attributes: { rows: 4, id: `answer-${id}`, placeholder: "Explain this in your own words before revealing the comparison answer." },
  });
  textarea.value = state.answers[id] ?? "";
  textarea.addEventListener("input", () => updateState({ answers: { ...getState().answers, [id]: textarea.value } }));
  return element("section", { className: "reconstruction-prompt" }, [
    element("label", { text: question, attributes: { for: `answer-${id}` } }),
    textarea,
  ]);
}


export function renderReconstruction(root, state) {
  const prompts = element("div", { className: "reconstruction-list" }, PROMPTS.map((prompt) => promptCard(prompt, state)));
  const reveal = element("button", { className: "action-button", text: "Reveal comparison answers" });
  const answers = element("div", { className: "model-answers", attributes: { "aria-live": "polite" } });
  reveal.addEventListener("click", () => {
    answers.replaceChildren(...PROMPTS.map(([id, question, answer]) => element("section", { className: "model-answer" }, [
      element("h3", { text: question }),
      element("p", { text: answer }),
    ])));
    reveal.disabled = true;
    reveal.textContent = "Comparison answers revealed—revise your explanation above";
  });

  root.replaceChildren(element("article", { className: "chapter" }, [
    element("div", { className: "chapter-kicker", text: "Chapter 8 · reconstruction check" }),
    element("h2", { text: "Can you rebuild the argument without the diagrams?" }),
    element("p", { className: "lede", text: "Recognition is not understanding. Explain each link from memory, then compare—not for a fake score, but to find which distinction still collapses in your mental model." }),
    evidenceBadge("inferred", "your reconstruction", "Self-comparison exercise; no automated semantic grading."),
    prompts,
    reveal,
    answers,
    element("section", { className: "argument-chain" }, [
      ["Physical signal", "path-length change alters interference"],
      ["Topology", "fixes the discrete instrument graph"],
      ["Bounded θ", "encodes physically valid component settings"],
      ["Simulator", "returns sensitivity, powers, loss, and feasibility"],
      ["Adam state", "turns gradients and memory into z updates"],
      ["Archive/reset", "protects scoreability while changing search state"],
      ["Paired evidence", "tests transfer one topology at a time"],
    ].map(([title, detail], index) => element("div", { className: "argument-step" }, [
      element("span", { text: String(index + 1).padStart(2, "0") }),
      element("strong", { text: title }),
      element("p", { text: detail }),
    ]))),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "The compact thesis" }),
      element("p", { text: "Learn2Design asks an algorithm to search a bounded, constrained scientific-design space on unseen graphs. Adam's memory and a protected feasible archive make reset decisions meaningful. Paired experiments support specific state transitions, while hidden-topology and four-hour transfer remain empirical questions rather than assumptions." }),
    ]),
  ]));
}

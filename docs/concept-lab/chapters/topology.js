import { element, evidenceBadge, explanation } from "../components.js";
import { svgElement } from "../plots.js";


function topologyDiagram() {
  const svg = svgElement("svg", { viewBox: "0 0 540 300", role: "img", "aria-label": "Optical connection graph with parameter indices: laser theta 1, splitter theta 2, mirror theta 3, squeezer theta 4 and 5" });
  const nodes = [
    [45, 150, "laser", "θ₁"], [150, 150, "splitter", "θ₂"],
    [290, 60, "mirror", "θ₃"], [290, 230, "squeezer", "θ₄, θ₅"],
    [415, 150, "combiner", ""], [500, 150, "detector", ""],
  ];
  [[0, 1], [1, 2], [1, 3], [2, 4], [3, 4], [4, 5]].forEach(([a, b]) => {
    svg.append(svgElement("line", { x1: nodes[a][0], y1: nodes[a][1], x2: nodes[b][0], y2: nodes[b][1], stroke: "#8b9c95", "stroke-width": 2 }));
  });
  nodes.forEach(([x, y, name, coordinate]) => {
    svg.append(svgElement("circle", { cx: x, cy: y, r: 29, fill: coordinate ? "#e7f1ef" : "#fff", stroke: "#006f68", "stroke-width": 2 }));
    [[coordinate, y + 5, "#006f68"], [name, y + 51, "#151714"]].forEach(([value, ty, fill]) => {
      const label = svgElement("text", { x, y: ty, fill, "font-size": 15, "text-anchor": "middle" });
      label.textContent = value;
      svg.append(label);
    });
  });
  return svg;
}

export function renderTopology(root, state) {
  const definitions = [
    ["Topology G", "The fixed experiment structure: which optical components exist and how their ports are connected."],
    ["Parameters θ", "The tunable physical settings on that structure, including powers, reflectivities, phases, lengths, masses, and squeezing."],
    ["Candidate (G, θ)", "One complete detector design: a discrete structure together with one assignment of continuous settings."],
    ["Optimizer seed", "Randomness inside the search on the same topology; changing it creates another attempt, not another instrument structure."],
  ];
  const parameterRows = [
    ["laser", "input power", "bounded scalar"],
    ["splitter", "reflectivity", "0 … 1"],
    ["mirror", "microscopic tuning", "bounded phase"],
    ["squeezer", "strength + angle", "bounded pair"],
  ];
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "The graph is fixed. Its physical settings are not." }),
    element("p", { className: "lede", text: "A topology says which optical components exist and how light can travel between them. The optimizer does not rewrite that graph; it tunes the aligned continuous properties of its nodes and paths." }),
    evidenceBadge("schematic", "topology teaching diagram", "Not the measured graph for topology seed 147."),
    element("section", { className: "concept-section" }, [
      element("h3", { text: "Topology is part of the experiment configuration, but not the whole configuration" }),
      element("p", { text: "It is useful to think of topology as the experimental apparatus before its knobs are set. In an electrical circuit, the schematic fixes which components are wired together; resistor values and supply voltages then determine how that circuit behaves. Here, G plays the role of the schematic and θ plays the role of the settings." }),
      element("dl", { className: "definition-table" }, definitions.flatMap(([term, description]) => [
        element("dt", { text: term }), element("dd", { text: description }),
      ])),
    ]),
    element("div", { className: "topology-layout" }, [
      element("section", { className: "interactive-panel" }, [
        element("h3", { text: "Fixed discrete structure" }),
        topologyDiagram(),
        element("p", { className: "muted", text: "Lines show optical connections. Node positions are for readability, not physical distances. Matching θ indices connect each component to its tunable settings." }),
      ]),
      element("section", { className: "interactive-panel" }, [
        element("h3", { text: "Aligned continuous vector θ" }),
        element("div", { className: "parameter-table" }, parameterRows.map(([node, property, range], index) =>
          element("div", { className: "parameter-row" }, [
            element("code", { text: index === 3 ? "θ₄, θ₅" : `θ${index + 1}` }),
            element("strong", { text: `${node} · ${property}` }),
            element("span", { text: range }),
          ]),
        )),
        element("p", { className: "vector-note", text: `Topology evidence unit ${state.selectedTopology} → roughly 200 aligned coordinates in the actual benchmark.` }),
      ]),
    ]),
    explanation(
      "Topology seeds and optimizer seeds test different things",
      "Changing the optimizer seed creates another stochastic attempt on the same outer problem. Generalization is tested across topology graphs, not optimizer seeds.",
    ),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "topology G fixed  →  choose θ ∈ Θ(G)" }),
      element("p", { text: "The outer sample is G. The inner search finds θ. A submission succeeds only if its search rule transfers across new G." }),
    ]),
  ]));
}

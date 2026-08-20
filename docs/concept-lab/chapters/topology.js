import { element, evidenceBadge, explanation } from "../components.js";
import { svgElement } from "../plots.js";


function topologyDiagram() {
  const svg = svgElement("svg", { viewBox: "0 0 760 310", role: "img", "aria-label": "Schematic optical topology graph" });
  const edges = [[95, 150, 250, 150], [250, 150, 430, 70], [250, 150, 430, 230], [430, 70, 620, 150], [430, 230, 620, 150], [620, 150, 700, 150]];
  const edgeGroup = svgElement("g", { stroke: "#8b94a4", "stroke-width": 5, fill: "none" });
  edges.forEach(([x1, y1, x2, y2]) => edgeGroup.append(svgElement("line", { x1, y1, x2, y2 })));
  const nodes = [
    [95, 150, "laser", "#fff2d8"], [250, 150, "splitter", "#e1f3ef"],
    [430, 70, "mirror", "#fff"], [430, 230, "squeezer", "#ebf1fb"],
    [620, 150, "combiner", "#e1f3ef"], [700, 150, "detector", "#fff0ed"],
  ];
  svg.append(edgeGroup);
  nodes.forEach(([x, y, label, color]) => {
    svg.append(svgElement("circle", { cx: x, cy: y, r: 48, fill: color, stroke: "#15213a", "stroke-width": 3 }));
    const text = svgElement("text", { x, y: y + 5, fill: "#15213a", "font-size": 15, "font-weight": 700, "text-anchor": "middle" });
    text.textContent = label;
    svg.append(text);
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
        element("p", { className: "muted", text: "The real UIFO graph is larger. This diagram teaches the distinction between structure and settings." }),
      ]),
      element("section", { className: "interactive-panel" }, [
        element("h3", { text: "Aligned continuous vector θ" }),
        element("div", { className: "parameter-table" }, parameterRows.map(([node, property, range], index) =>
          element("div", { className: "parameter-row" }, [
            element("code", { text: `θ${index + 1}` }),
            element("strong", { text: `${node} · ${property}` }),
            element("span", { text: range }),
          ]),
        )),
        element("p", { className: "vector-note", text: `Topology evidence unit ${state.selectedTopology} → roughly 200 aligned coordinates in the actual benchmark.` }),
      ]),
    ]),
    explanation(
      "Topology seeds and optimizer seeds test different things",
      "No. It is another stochastic attempt on the same outer problem. Generalization is tested across topology graphs, not optimizer seeds.",
    ),
    element("section", { className: "equation-block" }, [
      element("p", { className: "equation", text: "topology G fixed  →  choose θ ∈ Θ(G)" }),
      element("p", { text: "The outer sample is G. The inner search finds θ. A submission succeeds only if its search rule transfers across new G." }),
    ]),
  ]));
}

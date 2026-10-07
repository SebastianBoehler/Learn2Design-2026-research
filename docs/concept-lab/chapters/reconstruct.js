import { element, evidenceBadge } from "../components.js";


const ARGUMENT = [
  ["Physical signal", "A gravitational wave changes relative optical path length, which changes interference at the detector."],
  ["Topology and parameters", "The topology fixes the component graph; the continuous vector sets how that fixed instrument behaves."],
  ["Bounds and constraints", "A coordinate map keeps each parameter inside its interval, while separate simulator checks enforce coupled power limits."],
  ["Loss and feasibility", "The sensitivity term ranks designs relative to Voyager, but only physically feasible designs may enter the scored archive."],
  ["Optimizer state", "Adam's moments and counter influence every update, so resetting memory changes the trajectory even at the same point."],
  ["Reset evidence", "Paired forks isolate the effect of keeping or clearing memory, while the feasible archive protects the best valid result."],
  ["Evidence rungs", "A mechanism running, merit admissions and a better incumbent are weaker than a matched four-hour endpoint win. Our retained failures sit at the later rungs."],
  ["Scientific claim", "Measured runs support specific effects on tested topologies. In official Round 3 we fell from rank 10/60 to 17/67; hidden-topology and four-hour transfer remain open."],
];


export function renderReconstruction(root) {
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "What the complete argument establishes" }),
    element("p", { className: "lede", text: "The benchmark is not simply a search for a small number. It is a test of whether one algorithm can design valid scientific instruments across unseen discrete structures under a fixed computational budget." }),
    evidenceBadge("inferred", "article synthesis", "Conclusion assembled from the physical model, measured reset evidence and official Round 3 standing."),
    element("section", { className: "argument-chain" }, [
      ...ARGUMENT.map(([title, detail], index) => element("div", { className: "argument-step" }, [
      element("span", { text: String(index + 1).padStart(2, "0") }),
      element("strong", { text: title }),
      element("p", { text: detail }),
      ])),
    ]),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "The compact thesis" }),
      element("p", { text: "Learn2Design asks an algorithm to search a bounded, constrained scientific-design space on unseen graphs. The submission is a search rule whose state has separable parts: point, optimizer memory, archive and clock. A protected feasible archive makes reset decisions safe to try, but a change only counts once it survives the evidence rungs, and so far our resets have not." }),
    ]),
  ]));
}

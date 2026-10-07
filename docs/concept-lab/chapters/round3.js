import { element, evidenceBadge, metric } from "../components.js";
import { createClockExplorer } from "./clock-explorer.js";
import { createMethodRungs } from "./method-rungs.js";

const ROUNDS = [["1", ".885837", "31 / 43"], ["2", ".178576", "10 / 60"], ["3", ".179214", "17 / 67"]];

export function renderRound3(root, _state, _bundle, anytime = null) {
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "Official Round 3: a mechanism that runs is not yet a win" }),
    element("p", { className: "lede", text: "Our submitted algorithm kept almost the same mean loss in Round 3 (0.178576 to 0.179214), yet its standing fell from 10th of 60 to 17th of 67. Topologies and entrants differ between rounds, so this does not isolate a method regression. It does show that a nearly flat mean is not a safe position." }),
    evidenceBadge("measured", "official Round 3 files, rehashed", "67 participants, 670 runs, 4020 checkpoints. Topology seeds differ between rounds, so this is not a causal claim about the method."),
    element("table", { className: "round-table" }, [
      element("thead", {}, element("tr", {}, ["Round", "Own mean loss", "Rank / participants"].map((text) => element("th", { text })))),
      element("tbody", {}, ROUNDS.map((row) => element("tr", {}, row.map((text) => element("td", { text }))))),
    ]),
    element("div", { className: "metric-grid three" }, [
      metric("Own minus rank 10", "+0.243293", "mean loss; survives every one-case omission"),
      metric("Own final-best time", "237.3 min", "all ten cases after 228 min: late discovery"),
      metric("Evaluations", "140,146 vs 1,958", "own vs winner mean; throughput alone does not explain rank"),
    ]),
    element("h3", { text: "Four rungs of evidence" }),
    element("p", { text: "A change to the search earns trust one rung at a time. Several of our retained experiments cleared the first rungs and failed at the later ones. That is the finding, and it is why the earlier reset results above are scoped to their horizon: the 20-minute reset pairs were never four-hour evidence." }),
    element("figure", { className: "static-figure" }, [
      element("img", { attributes: { src: "./figures/fig-evidence-ladder.svg", alt: "Four rungs: mechanism runs, search accepts it, incumbent improves, endpoint wins. Retained PBS, F5, GADE and QN results clear the first two rungs but not the last two." } }),
      element("figcaption", { text: "Schematic of evidence classes. Quantities are quoted from the technical report. PBS renewal remains unexercised; GADE S2 and S3 return their initial donor with about 84% nonfinite update gradients." }),
    ]),
    createMethodRungs(),
    anytime ? createClockExplorer(anytime) : element("p", { className: "muted", text: "Measured clock curves unavailable." }),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "What this does not show" }),
      element("p", { text: "It does not show that resetting is wrong, and the winning method is unknown to us: evaluation counts identify no competitor solver. It shows that mechanism activation and merit admissions are not endpoint evidence, and that small exposed panels predict no hidden-topology rank." }),
    ]),
  ]));
}

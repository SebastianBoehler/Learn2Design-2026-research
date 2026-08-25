import { element, evidenceBadge, metric, unavailableEvidence } from "../components.js";
import { forkBarPlot, metaPolicyPlot, pairedDeltaPlot, twoArmPlot, validateMeasuredDataset } from "../evidence-plots.js";


function evidencePanel(title, question, dataset, content) {
  return element("section", { className: "evidence-panel" }, [
    element("div", { className: "evidence-panel-header" }, [
      element("div", {}, [element("h3", { text: title }), element("p", { className: "evidence-question", text: question })]),
      evidenceBadge(dataset.evidence.kind, dataset.evidence.source, dataset.evidence.qualification),
    ]),
    ...content,
    element("p", { className: "qualification", text: dataset.evidence.qualification }),
  ]);
}


function renderUnavailable(root, error) {
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "Measured claims stay hidden until their sources validate." }),
    unavailableEvidence(error?.message ?? "The validated evidence bundle has not loaded."),
    element("p", { text: "The schematic chapters remain usable. This chapter never substitutes illustrative or cached numbers for missing measured evidence." }),
  ]));
}


export function renderEvidence(root, state, bundle) {
  if (!bundle) {
    renderUnavailable(root);
    return;
  }
  let exp051;
  let exp052;
  let exp055;
  let exp065;
  try {
    exp051 = validateMeasuredDataset(bundle.datasets.exp051);
    exp052 = validateMeasuredDataset(bundle.datasets.exp052_053);
    exp055 = validateMeasuredDataset(bundle.datasets.exp055);
    exp065 = validateMeasuredDataset(bundle.datasets.exp065);
  } catch (error) {
    renderUnavailable(root, error);
    return;
  }
  const s51 = exp051.summary;
  const s52 = exp052.summary;
  const s55 = exp055.summary;

  root.replaceChildren(element("article", { className: "chapter" }, [
    element("h2", { text: "What did the paired runs actually teach us?" }),
    element("p", { className: "lede", text: "A mechanism lesson becomes evidence only when the comparison preserves identity: same topology, paired initialization, compatible clock, and—when testing a reset—one common state before the fork." }),
    evidencePanel(
      "Submission candidate versus clipped Adam",
      "EXP-051 · Does the exact candidate beat its control at 20 minutes?",
      exp051,
      [
        element("div", { className: "metric-grid four" }, [
          metric("Adam mean", s51.adam_mean.toFixed(3)),
          metric("Candidate mean", s51.candidate_mean.toFixed(3)),
          metric("Paired mean Δ", s51.mean_delta.toFixed(3), "negative favors candidate"),
          metric("Topology wins", `${s51.candidate_wins}/10`),
        ]),
        element("div", { className: "evidence-chart" }, [pairedDeltaPlot(exp051.rows)]),
        element("div", { className: "interpretation" }, [
          evidenceBadge("inferred", "validated EXP-051 paired rows", "Inference is limited to this strict 1,200-second public-topology screen."),
          element("p", { text: "The candidate had the lower mean and won six pairs, but the four losses matter: the mechanism is not uniformly superior across topologies." }),
        ]),
      ],
    ),
    evidencePanel(
      "One shared prefix, three tail actions",
      "EXP-052/053 · Which state transition creates headroom?",
      exp052,
      [
        element("div", { className: "metric-grid three" }, [
          metric("Continue mean", s52.continue_mean.toFixed(3)),
          metric("Reset-current mean", s52.current_reset_mean.toFixed(3)),
          metric("Reanchor mean", s52.archive_reset_mean.toFixed(3)),
        ]),
        element("div", { className: "evidence-chart" }, [forkBarPlot(exp052.rows)]),
        element("p", { text: "Because every arm begins from the exact same 600-second checkpoint, the tail contrast isolates the reset action. That is a causal mechanism fork—not an end-to-end submission estimate." }),
      ],
    ),
    evidencePanel(
      "Archive versus continuation with a frozen selector",
      "EXP-055 · Can online state diagnose when reanchoring helps?",
      exp055,
      [
        element("div", { className: "metric-grid four" }, [
          metric("Archive wins", `${s55.archive_win_count}/6`),
          metric("Always-archive mean", s55.always_archive_mean_loss.toFixed(3)),
          metric("Always-continue mean", s55.always_continue_mean_loss.toFixed(3)),
          metric("Selector mean regret", s55.selector_mean_regret.toFixed(3)),
        ]),
        element("div", { className: "evidence-chart" }, [twoArmPlot(exp055.rows)]),
        element("p", { text: "An online selector is a frozen decision rule that reads only state available at the fork—such as descent alignment—and chooses the next action before either future tail is observed. It is not an oracle that retrospectively picks the lower loss." }),
        element("div", { className: "no-promotion" }, [
          element("strong", { text: "Prospective descriptive—no promotion" }),
          element("p", { text: `The frozen selector was correct ${s55.selector_correct_count}/6 with maximum regret ${s55.selector_max_regret.toFixed(3)}. The persisted gate explicitly says submission_change_authorized = false.` }),
        ]),
      ],
    ),
    evidencePanel(
      "Outer learning loop: label a decision without training one",
      "EXP-065 · Could one shared policy choose rescue or archive reset across topologies?",
      exp065,
      [
        element("div", { className: "metric-grid three" }, [
          metric("Observed topologies", String(exp065.rows.length)),
          metric("Rescue-favoring pairs", `${exp065.rows.filter((row) => row.delta < 0).length}/${exp065.rows.length}`, "lower delta favors rescue"),
          metric("Trained controller", "No"),
        ]),
        element("div", { className: "evidence-chart" }, [metaPolicyPlot(exp065.rows)]),
        element("div", { className: "meta-policy-legend", attributes: { "aria-label": "EXP-065 development labels" } }, [
          element("span", { className: "legend-rescue", text: "● rescue label" }),
          element("span", { className: "legend-archive", text: "■ archive label" }),
          element("span", { className: "legend-tie", text: "◆ tie" }),
        ]),
        element("p", { text: "The inner loop optimizes one fixed topology, then makes a paired common-state fork between rescue and archive reset. Pairing keeps the topology and checkpoint fixed, so the delta compares the two next actions rather than unrelated finished runs." }),
        element("p", { text: "The outer-learning idea is to use those topology-level labels to ask whether one rule could choose an action on a fresh graph. Here the zero-alignment separator is posthoc: it was drawn after these five development outcomes were known, so it is an explanatory hypothesis rather than an online decision rule." }),
        element("div", { className: "no-promotion" }, [
          element("strong", { text: "No trained controller" }),
          element("p", { text: "Topology 177 began with 374 feasible prefix evaluations, and both tails retained that inherited prefix archive. The archive tail produced 1/955 feasible evaluations; rescue produced 0/952. Their equal best loss does not establish equal action quality or validate the separator." }),
        ]),
      ],
    ),
    element("section", { className: "generalization-grid" }, [
      element("div", {}, [
        element("h3", { text: "Difficulty and useful reset timing vary by graph" }),
        element("p", { className: "evidence-question", text: "Why is the effect topology-dependent?" }),
        element("p", { text: "Topology changes the optical pathways, parameter count and coupling, feasible region, and loss geometry. The same reset rule can rescue one graph and slightly regress another." }),
      ]),
      element("div", {}, [
        element("h3", { text: "A paired development estimate, not the hidden distribution" }),
        element("p", { className: "evidence-question", text: "What do ten topologies mean?" }),
        element("p", { text: "Ten selected public topologies reveal heterogeneity and paired mean behavior. They do not prove that hidden topologies are equally difficult, cover every edge case, or determine a four-hour organizer score." }),
      ]),
      element("div", {}, [
        element("h3", { text: "Invariants transfer more safely than percentages" }),
        element("p", { className: "evidence-question", text: "What transfers to four hours?" }),
        element("p", { text: "A 60% reset means 60% of the scored clock, so it scales from 12 minutes in a 20-minute screen to 144 minutes in four hours. Its measured benefit does not automatically scale; longer trajectories may settle, escape, or change state." }),
      ]),
    ]),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "Evidence ladder" }),
      element("p", { text: "Schematic state transition → common-prefix causal fork → fresh topology-paired end-to-end screen → organizer hidden-topology evaluation. Each rung answers a different question; none should be arithmetically added to another." }),
    ]),
  ]));
}

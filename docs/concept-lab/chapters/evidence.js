import { element, evidenceBadge, metric, unavailableEvidence } from "../components.js";
import { forkBarPlot, pairedDeltaPlot, twoArmPlot, validateMeasuredDataset } from "../evidence-plots.js";


function evidencePanel(title, question, dataset, content) {
  return element("section", { className: "evidence-panel" }, [
    element("div", { className: "evidence-panel-header" }, [
      element("div", {}, [element("span", { className: "panel-question", text: question }), element("h3", { text: title })]),
      evidenceBadge(dataset.evidence.kind, dataset.evidence.source, dataset.evidence.qualification),
    ]),
    ...content,
    element("p", { className: "qualification", text: dataset.evidence.qualification }),
  ]);
}


function renderUnavailable(root, error) {
  root.replaceChildren(element("article", { className: "chapter" }, [
    element("div", { className: "chapter-kicker", text: "Chapter 7 · evidence and generalization" }),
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
  try {
    exp051 = validateMeasuredDataset(bundle.datasets.exp051);
    exp052 = validateMeasuredDataset(bundle.datasets.exp052_053);
    exp055 = validateMeasuredDataset(bundle.datasets.exp055);
  } catch (error) {
    renderUnavailable(root, error);
    return;
  }
  const s51 = exp051.summary;
  const s52 = exp052.summary;
  const s55 = exp055.summary;

  root.replaceChildren(element("article", { className: "chapter" }, [
    element("div", { className: "chapter-kicker", text: "Chapter 7 · evidence and generalization" }),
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
    element("section", { className: "generalization-grid" }, [
      element("div", {}, [
        element("span", { className: "panel-question", text: "Why topology-dependent?" }),
        element("h3", { text: "Difficulty and useful reset timing vary by graph" }),
        element("p", { text: "Topology changes the optical pathways, parameter count and coupling, feasible region, and loss geometry. The same reset rule can rescue one graph and slightly regress another." }),
      ]),
      element("div", {}, [
        element("span", { className: "panel-question", text: "What do ten topologies mean?" }),
        element("h3", { text: "A paired development estimate, not the hidden distribution" }),
        element("p", { text: "Ten selected public topologies reveal heterogeneity and paired mean behavior. They do not prove that hidden topologies are equally difficult, cover every edge case, or determine a four-hour organizer score." }),
      ]),
      element("div", {}, [
        element("span", { className: "panel-question", text: "What transfers to four hours?" }),
        element("h3", { text: "Invariants transfer more safely than percentages" }),
        element("p", { text: "A 60% reset means 60% of the scored clock, so it scales from 12 minutes in a 20-minute screen to 144 minutes in four hours. Its measured benefit does not automatically scale; longer trajectories may settle, escape, or change state." }),
      ]),
    ]),
    element("section", { className: "takeaway" }, [
      element("strong", { text: "Evidence ladder" }),
      element("p", { text: "Schematic state transition → common-prefix causal fork → fresh topology-paired end-to-end screen → organizer hidden-topology evaluation. Each rung answers a different question; none should be arithmetically added to another." }),
    ]),
  ]));
}

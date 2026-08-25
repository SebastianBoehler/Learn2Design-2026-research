import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

import {
  buildMetaPolicySeries,
  buildDeltaSeries,
  buildForkSeries,
  describeMetaPolicySeries,
  metaPolicyPlot,
  validateMeasuredDataset,
} from "../../docs/concept-lab/evidence-plots.js";


const bundle = JSON.parse(readFileSync(new URL("../../docs/concept-lab/data/evidence.json", import.meta.url)));


class SvgNode {
  constructor(tagName) {
    this.tagName = tagName;
    this.attributes = {};
    this.children = [];
    this.textContent = "";
  }

  setAttribute(name, value) { this.attributes[name] = value; }
  append(...children) { this.children.push(...children); }
}


test("EXP-051 delta series preserves topology pairing", () => {
  const dataset = validateMeasuredDataset(bundle.datasets.exp051);
  const series = buildDeltaSeries(dataset.rows, "delta");

  assert.deepEqual(series.map((row) => row.seed), Array.from({ length: 10 }, (_, index) => 137 + index));
  assert.equal(series.filter((row) => row.candidateWins).length, 6);
  assert.ok(Math.abs(series.reduce((sum, row) => sum + row.delta, 0) / 10 - (-0.9157230556146649)) < 1e-12);
});


test("common-prefix fork series keeps all three arms aligned", () => {
  const dataset = validateMeasuredDataset(bundle.datasets.exp052_053);
  const series = buildForkSeries(dataset.rows);

  assert.deepEqual(series.map((row) => row.seed), [147, 148, 149, 150]);
  assert.deepEqual(Object.keys(series[0]), ["seed", "continue", "resetCurrent", "reanchorArchive"]);
  assert.ok(series.every((row) => Number.isFinite(row.continue + row.resetCurrent + row.reanchorArchive)));
});


test("measured dataset validation fails closed", () => {
  assert.throws(() => validateMeasuredDataset({ evidence: { kind: "schematic" }, rows: [] }), /measured/);
  assert.throws(() => validateMeasuredDataset({ evidence: { kind: "measured" } }), /rows/);
});


test("EXP-065 plot preserves sign and topology labels", () => {
  const source = bundle.datasets.exp065.rows;
  const series = buildMetaPolicySeries(source);

  assert.deepEqual(series.map(({ seed }) => seed), [173, 174, 175, 176, 177]);
  assert.ok(series.every((row, index) => row.descentAlignment === -source[index].raw_gradient_update_cosine));
  assert.deepEqual(series.filter(({ delta }) => delta < 0).map(({ seed }) => seed), [174, 176]);
});


test("EXP-065 plot description exposes every measured row", () => {
  const description = describeMetaPolicySeries(bundle.datasets.exp065.rows);

  assert.equal(description, [
    "EXP-065 paired rescue-versus-archive outcomes. Lower rescue-minus-archive delta favors rescue; the zero-alignment separator is posthoc.",
    "Topology 173: descent alignment 0.300134; rescue-minus-archive delta 0.000268; development label archive-reset.",
    "Topology 174: descent alignment -0.171286; rescue-minus-archive delta -3.286966; development label role-prior-rescue.",
    "Topology 175: descent alignment 0.426964; rescue-minus-archive delta 2.166648; development label archive-reset.",
    "Topology 176: descent alignment -0.069077; rescue-minus-archive delta -0.258454; development label role-prior-rescue.",
    "Topology 177: descent alignment 0.093184; rescue-minus-archive delta 0.000000; development label tie.",
    "Topology 177 retained 374 feasible prefix evaluations; both tails retained that inherited prefix archive; the archive tail produced 1/955 feasible evaluations, and rescue produced 0/952.",
  ].join(" "));
});


test("EXP-065 plot renders coordinates and accessible evidence wiring", () => {
  globalThis.document = { createElementNS: (_namespace, tagName) => new SvgNode(tagName) };
  try {
    const svg = metaPolicyPlot(bundle.datasets.exp065.rows);
    const [titleId, descriptionId] = svg.attributes["aria-labelledby"].split(" ");
    const title = svg.children.find((node) => node.attributes.id === titleId);
    const description = svg.children.find((node) => node.attributes.id === descriptionId);
    const points = svg.children.filter((node) => node.attributes["aria-label"]);
    const separator = svg.children.find((node) => node.attributes["stroke-dasharray"]);

    assert.equal(svg.attributes.role, "img");
    assert.match(title.textContent, /rescue-minus-archive/);
    assert.match(description.textContent, /374 feasible prefix evaluations/);
    assert.equal(points.length, 5);
    assert.ok(points.every((node) => !Object.values(node.attributes).join(" ").includes("NaN")));
    assert.equal(separator.attributes.x1, separator.attributes.x2);
  } finally {
    delete globalThis.document;
  }
});

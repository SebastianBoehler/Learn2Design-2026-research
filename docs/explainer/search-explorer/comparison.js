const el = (id) => document.getElementById(id);
const archive = JSON.parse(el("data").textContent);
const palette = ["#198a72", "#5a81e4", "#c27124", "#bd51a1", "#a48a13", "#c55c5c", "#7d71c6"];
const kinds = {sample: "Evaluation sample", traj: "Checkpoint", commit: "Commit slot", final: "Final", endpoint: "Atlas endpoint"};
const notes = {
  share: "Carrier-power overlap map. Nearby points share similar power routing. This projection does not establish optimizer basin boundaries.",
  physics: "Fixed retrospective PCA of physics-scaled coordinates. Distances omit higher dimensions.",
  unit: "Fixed retrospective PCA of bounded coordinates. Distances omit higher dimensions.",
  time: "Objective time reported for each point. Atlas endpoints use run budget. Commit values are optimizer merit.",
};
let rows = [];
let visible = [];
let selected = null;
let hits = [];
let colors = new Map();
let menuRows = [];
let sampleCount = 0;
const pins = new Set();

function option(value, label) {
  return new Option(label, value);
}

function extent(values) {
  if (!values.length) return [0, 1];
  const lo = Math.min(...values);
  const hi = Math.max(...values);
  const padding = (hi - lo || 1) * 0.06;
  return [lo - padding, hi + padding];
}

function panel(id, xDomain, yDomain, labels, ticks = {}) {
  const canvas = el(id);
  const width = Math.max(canvas.clientWidth, 100);
  const height = Math.max(canvas.clientHeight, 100);
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);
  const [left, right, top, bottom] = [62, width - 18, 12, height - 34];
  const x = (n) => left + (n - xDomain[0]) / (xDomain[1] - xDomain[0]) * (right - left);
  const y = (n) => bottom - (n - yDomain[0]) / (yDomain[1] - yDomain[0]) * (bottom - top);
  ctx.strokeStyle = getComputedStyle(canvas).color;
  ctx.fillStyle = ctx.strokeStyle;
  ctx.font = "11px system-ui";
  const autoTicks = ([lo, hi]) => Array.from({length: 5}, (_, i) => lo + (hi - lo) * i / 4);
  function grid(x1, y1, x2, y2) {
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.stroke();
  }
  ctx.globalAlpha = 0.2;
  for (const n of ticks.x || autoTicks(xDomain)) grid(x(n), top, x(n), bottom);
  for (const n of autoTicks(yDomain)) grid(left, y(n), right, y(n));
  ctx.globalAlpha = 0.85;
  ctx.textAlign = "right";
  for (const n of autoTicks(yDomain)) ctx.fillText(n.toFixed(2), left - 6, y(n) + 4);
  ctx.textAlign = "center";
  for (const n of ticks.x || autoTicks(xDomain)) {
    ctx.fillText(ticks.formatX ? ticks.formatX(n) : n.toFixed(1), x(n), bottom + 14);
  }
  ctx.fillText(labels[0], (left + right) / 2, height - 3);
  ctx.save();
  ctx.translate(11, (top + bottom) / 2);
  ctx.rotate(-Math.PI / 2);
  ctx.fillText(labels[1], 0, 0);
  ctx.restore();
  ctx.globalAlpha = 1;
  return {ctx, x, y};
}

function color(row) {
  return colors.get(row.arm);
}

function coverage() {
  const samples = hits.filter(({row}) => row.kind === "sample").length;
  const spectra = hits.filter(({row}) => row.spectrum).length;
  el("coverage").textContent = `${samples.toLocaleString()} of ${sampleCount.toLocaleString()} evaluation samples · ${hits.length - samples} mapped points · ${spectra} spectra shown`;
}

function drawMap() {
  const projection = el("projection").value;
  const is3d = projection === "3d";
  el("map").hidden = is3d;
  el("landscape").hidden = !is3d;
  el("landscape-controls").hidden = !is3d;
  const coords = (r) => projection === "time" ? [r.measured_t / 60, r.loss] : r[projection];
  const channel = el("color-by").value;
  const frequencyLoss = (row) => row.spectrum?.find(([hz]) => hz === Number(channel))?.[1];
  const values = rows.map(frequencyLoss).filter(Number.isFinite);
  const span = values.length ? [Math.min(...values), Math.max(...values)] : [0, 0];
  const pointColor = (row) => {
    if (channel === "run") return color(row);
    const value = frequencyLoss(row);
    if (!Number.isFinite(value)) return "#888";
    const fraction = (value - span[0]) / (span[1] - span[0] || 1);
    return `hsl(${210 - fraction * 200} 70% 48%)`;
  };
  const scale = channel === "run" ? "" :
    ` Blue ${span[0].toFixed(2)} → orange ${span[1].toFixed(2)} at ${Number(channel).toPrecision(4)} Hz. Gray points lack that measurement.`;
  if (is3d) {
    const {hits: projected, faces} = lossLandscape(el("landscape"), rows, visible, camera.state, selected, pins,
      pointColor, el("mesh").checked);
    hits = projected;
    coverage();
    el("reveal-time").textContent = `${el("reveal").value} min`;
    const surface = el("mesh").checked ? ` ${faces} surface facets. Height per cell is the lowest loss across at least three feasible samples.` : "";
    el("projection-note").textContent =
      `Drag to orbit · Shift-drag to pan · Scroll to zoom. The two axes show a fixed projection of the design parameters.${surface}${scale}`;
    return;
  }
  const all = rows.map(coords).filter(Boolean);
  const xLabel = {share: "Power-map axis 1", physics: "Physics PC1", unit: "Bounded PC1", time: "Objective time (min)"};
  const yLabel = {share: "Power-map axis 2", physics: "Physics PC2", unit: "Bounded PC2", time: "Loss / merit ↓"};
  const {ctx, x, y} = panel("map", extent(all.map(p => p[0])), extent(all.map(p => p[1])),
    [xLabel[projection], yLabel[projection]]);
  hits = [];
  for (const row of visible) {
    const point = coords(row);
    if (!point) continue;
    hits.push({row, x: x(point[0]), y: y(point[1])});
  }
  for (const hit of hits) {
    const {row, x: xx, y: yy} = hit;
    const focus = row === selected || pins.has(row);
    ctx.fillStyle = pointColor(row);
    ctx.strokeStyle = pointColor(row);
    ctx.globalAlpha = focus ? 1 : row.kind === "sample" ? 0.24 : 0.73;
    ctx.beginPath();
    if (row.kind === "commit") ctx.rect(xx - 3, yy - 3, 6, 6);
    else ctx.arc(xx, yy, focus ? 6 : row.kind === "sample" ? 1.4 : 4, 0, Math.PI * 2);
    if (row.kind === "traj" || row.feasible === false) ctx.stroke();
    else ctx.fill();
    if (focus) {
      ctx.strokeStyle = getComputedStyle(el("map")).color;
      ctx.beginPath();
      ctx.arc(xx, yy, 8, 0, Math.PI * 2);
      ctx.stroke();
    }
  }
  coverage();
  el("projection-note").textContent = `${notes[projection]} Small dots show evaluation samples. Squares mark commit slots.${scale}`;
}

function drawSpectra() {
  const series = [...pins];
  if (selected?.spectrum && !pins.has(selected)) series.push(selected);
  const all = rows.flatMap(r => r.spectrum || []);
  const frequencies = [20, 50, 100, 250, 500, 1000, 2500, 5000];
  const range = all.length ? [Math.min(...all.map(p => p[0])), Math.max(...all.map(p => p[0]))] : [20, 5000];
  const domain = range.map(Math.log10);
  const xs = frequencies.filter(f => range[0] <= f && f <= range[1]);
  const {ctx, x, y} = panel("spectrum", domain, extent(all.map(p => p[1])), ["Frequency (Hz, log scale)", "Log loss ↓"],
    {x: xs.map(Math.log10), formatX: n => String(Math.round(10 ** n))});
  const legend = el("spectra-labels");
  legend.replaceChildren();
  const background = el("show-all").checked ? visible.filter(r => r.spectrum && !series.includes(r)) : [];
  if (!series.length && !background.length) {
    legend.textContent = "Select a point with an archived spectrum to plot it.";
    return;
  }
  function line(row, stroke, weight, opacity) {
    ctx.strokeStyle = stroke;
    ctx.lineWidth = weight;
    ctx.globalAlpha = opacity;
    ctx.beginPath();
    row.spectrum.forEach(([hz, loss], j) => {
      const px = x(Math.log10(hz));
      const py = y(loss);
      if (j === 0) ctx.moveTo(px, py);
      else ctx.lineTo(px, py);
    });
    ctx.stroke();
    ctx.globalAlpha = 1;
  }
  for (const row of background) line(row, color(row), 1, 0.19);
  if (background.length) legend.append(`${background.length} background spectra · `);
  series.forEach((row, i) => {
    const label = document.createElement("span");
    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.backgroundColor = palette[i % palette.length];
    label.append(swatch, ` ${pins.has(row) ? "Pinned" : "Selected"} · ${row.arm} · ${row.loss.toFixed(4)}  `);
    legend.append(label);
    line(row, palette[i % palette.length], row === selected ? 2.4 : 1.5, 1);
  });
}

function pointOption(row, i) {
  return option(String(i), `${row.arm} · ${kinds[row.kind]} · ${row.loss.toFixed(4)}`);
}

function updateSelection(row) {
  selected = row;
  const menu = el("point");
  if (menu.options.length > menuRows.length) menu.remove(menuRows.length);
  const index = menuRows.indexOf(row);
  if (row && index < 0) menu.add(pointOption(row, menuRows.length));
  menu.value = row ? String(index < 0 ? menuRows.length : index) : "";
  el("pin").disabled = !row?.spectrum || (pins.size >= 5 && !pins.has(row));
  el("pin").textContent = pins.has(row) ? "Unpin spectrum" : "Pin spectrum";
  el("clear").disabled = !pins.size;
  const provenance = row?.kind === "sample" ? `evaluation ${row.evaluation} · ${row.feasible ? "feasible" : "infeasible"}` :
    row?.valley >= 0 ? `route group ${row.valley + 1}` : "route unavailable";
  el("detail").textContent = row
    ? `${row.run} · ${kinds[row.kind]} · ${row.kind === "commit" ? "merit" : "loss"} ${row.loss.toFixed(5)} · ${(row.measured_t / 60).toFixed(1)} min · ${provenance} · ${row.spectrum ? "spectrum available" : "spectrum unavailable"}`
    : "No points match the filters.";
  drawMap();
  drawSpectra();
}

function filter() {
  const enabled = new Set([...el("runs").querySelectorAll(":checked")].map(input => input.value));
  const kind = el("kind").value;
  const projection = el("projection").value;
  const cutoff = 60 * Number(el("reveal").value);
  visible = rows.filter(r => enabled.has(r.arm) &&
    (projection !== "3d" || (r.physics && r.kind !== "commit" && r.measured_t <= cutoff)) &&
    (projection !== "share" || r.share) &&
    (kind === "all" || kind === r.kind || (kind === "atlas" && r.kind !== "sample") ||
      (kind === "spectra" && r.spectrum)));
  menuRows = visible.filter(row => row.kind !== "sample");
  el("point").replaceChildren(...menuRows.map(pointOption));
  updateSelection(visible.includes(selected) ? selected : visible.find(r => r.spectrum) || visible[0] || null);
}

function loadTopology() {
  const group = archive[el("topology").value];
  const samples = group.samples.flatMap(({run, arm, indices, values}) =>
    values.map(([measured_t, loss, feasible, p1, p2, u1, u2], i) => ({
      kind: "sample", run, arm, evaluation: indices[i], measured_t, loss, feasible: Boolean(feasible),
      physics: [p1, p2], unit: [u1, u2],
    })));
  sampleCount = samples.length;
  rows = [...samples, ...group.rows];
  pins.clear();
  const last = Math.ceil(Math.max(...rows.map(r => r.measured_t)) / 60);
  el("reveal").max = last;
  el("reveal").value = last;
  const frequencies = [...new Set(rows.flatMap(r => (r.spectrum || []).map(([hz]) => hz)))].sort((a, b) => a - b);
  el("color-by").replaceChildren(option("run", "Run group"), ...frequencies.map(hz =>
    option(String(hz), `Loss at ${Number(hz.toPrecision(4))} Hz`)));
  const arms = [...new Set(rows.map(r => r.arm))].sort();
  colors = new Map(arms.map((arm, i) => [arm, palette[i % palette.length]]));
  el("runs").replaceChildren(...arms.map(arm => {
    const label = document.createElement("label");
    const input = document.createElement("input");
    input.type = "checkbox";
    input.value = arm;
    input.checked = true;
    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.backgroundColor = colors.get(arm);
    label.append(input, swatch, arm);
    return label;
  }));
  filter();
}

el("topology").replaceChildren(...Object.keys(archive).sort((a, b) => a.localeCompare(b, undefined, {numeric: true})).map(key => option(key, key)));
el("topology").addEventListener("change", loadTopology);
const camera = attachCamera(el("landscape"), drawMap);
el("projection").addEventListener("change", filter);
el("reveal").addEventListener("input", filter);
el("mesh").addEventListener("change", drawMap);
el("reset-camera").addEventListener("click", camera.reset);
el("color-by").addEventListener("change", drawMap);
el("show-all").addEventListener("change", drawSpectra);
el("kind").addEventListener("change", filter);
el("runs").addEventListener("change", filter);
el("point").addEventListener("change", () => updateSelection(menuRows[Number(el("point").value)] ?? selected));
function selectPoint(event) {
  const rect = event.currentTarget.getBoundingClientRect();
  const distance = hit => Math.hypot(hit.x - (event.clientX - rect.left), hit.y - (event.clientY - rect.top));
  const closest = hits.reduce((best, hit) => !best || distance(hit) < distance(best) ? hit : best, null);
  if (closest && distance(closest) < 14) updateSelection(closest.row);
}
el("map").addEventListener("click", selectPoint);
el("landscape").addEventListener("click", selectPoint);
el("pin").addEventListener("click", () => {
  if (pins.has(selected)) pins.delete(selected);
  else if (selected?.spectrum && pins.size < 5) pins.add(selected);
  updateSelection(selected);
});
el("clear").addEventListener("click", () => { pins.clear(); updateSelection(selected); });
window.addEventListener("resize", () => { drawMap(); drawSpectra(); });
loadTopology();

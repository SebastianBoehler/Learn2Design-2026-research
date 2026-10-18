/* Section logic: loads evidence.json and atlas.json, wires controls, redraws on resize. */
(async () => {
  const { tip, f2, f3 } = Charts;
  const $ = id => document.getElementById(id);
  const load = async name => { try { const r = await fetch(name); return r.ok ? r.json() : null; } catch { return null; } };
  const [E, A] = await Promise.all([load('evidence.json'), load('atlas.json')]);
  const DEEP = 460626202;
  const redraws = [];
  const onResize = fn => { redraws.push(fn); fn(); };

  function seg(el, items, current, onPick) {
    el.innerHTML = '';
    items.forEach(([value, label]) => {
      const b = document.createElement('button');
      b.type = 'button'; b.textContent = label; b.setAttribute('aria-pressed', String(value === current));
      b.addEventListener('click', () => { [...el.children].forEach(c => c.setAttribute('aria-pressed', 'false')); b.setAttribute('aria-pressed', 'true'); onPick(value); });
      el.appendChild(b);
    });
  }

  /* Atlas helpers */
  const designs = (A && A.entries) || [];
  designs.forEach(d => {
    d.has = !!d.power_kw;
    d.an = d.has ? UIFO.analyze(d) : null;
    d.km = UIFO.decode(d.topology) ? Object.entries(d.params).filter(([k, v]) => /_/.test(k) && v.length >= 1000).length : 0;
    d.light = Object.keys(d.params).filter(k => k.endsWith('sus') && d.params[k].mass < 1).length;
  });
  const deep = designs.filter(d => d.seed === DEEP).sort((a, b) => a.loss - b.loss)[0];

  /* Hero */
  if (deep) {
    UIFO.draw($('hero-svg'), deep, { tip });
    const a = deep.an;
    $('hero-cap').innerHTML = `T${DEEP} · <span class="mono">${deep.topology}</span> · loss ${f3(deep.loss)}, recomputed ${f3(deep.recomputed)}` +
      (a ? ` · ${a.strong.length} arms above 3 MW (red). Hover any element.` : '. Hover any element.');
    $('f-designs').textContent = A.recomputed; $('f-topos').textContent = A.topologies;
  } else {
    UIFO.draw($('hero-svg'), { topology: 'HAAFGDDHB-LLSSLHSLLSLL' }, { tip });
    $('hero-cap').textContent = 'T460626202 · HAAFGDDHB-LLSSLHSLLSLL (atlas data not loaded).';
  }

  /* 1. Decoder */
  const chips = [['HAAFGDDHB-LLSSLHSLLSLL', 'Deepest (T460626202)']];
  if (E) Object.entries(E.seeds).forEach(([run, s]) => chips.push([E.topologies[s], `R3 case ${run}`]));
  function decodeShow(str) {
    const t = UIFO.decode(str);
    $('topo-input').setAttribute('aria-invalid', String(!t));
    if (!t) { $('decoder-text').textContent = 'Expected 9 letters A–H, a dash, then 12 letters L/S/D/H.'; return; }
    const lib = designs.filter(d => d.topology === t.string).sort((a, b) => a.loss - b.loss)[0];
    UIFO.draw($('decoder-svg'), lib || { topology: t.string }, { tip });
    const n = Object.values(t.centers).filter(c => c.kind === 'dbs').length;
    const counts = s => [...t.string.split('-')[1]].filter(c => c === s).length;
    $('decoder-text').textContent = `${n} circulators, ${9 - n} beamsplitters; ${counts('L')} lasers, ${counts('S')} squeezers, ` +
      `${counts('D')} detectors, ${counts('H')} homodynes.` + (lib ? ` Library design shown: loss ${f3(lib.loss)}.` : ' Not in the library: layout only.');
  }
  seg($('topo-chips'), chips, chips[0][0], v => { $('topo-input').value = v; decodeShow(v); });
  $('topo-input').addEventListener('input', e => decodeShow(e.target.value));
  decodeShow(chips[0][0]);

  /* 2. Gap */
  if (E) {
    const G = E.grid, O = E.official, cases = Object.keys(E.seeds);
    const off = (name, color, dash) => ({ name, color, dash, marks: true,
      points: Object.entries(O.checkpoints[name]).map(([m, v]) => [+m, v]).sort((a, b) => a[0] - b[0]) });
    const localMean = arm => G.map((m, i) => {
      const v = cases.map(c => { const cs = E.local[arm][c].curves.map(cu => cu[i]); return cs.includes(null) ? null : d3.mean(cs); });
      return [m, v.includes(null) ? null : d3.mean(v)];
    });
    let view = 'all';
    const draw = () => {
      let series, caption;
      if (view === 'all') {
        series = [off('Rank 1', 'var(--rival)'), off('Rank 2', 'var(--rival2)', '5 3'), off('Rank 3', 'var(--grey)', '2 3'),
          off('Us (N366)', 'var(--carrier)'),
          { name: 'C (local)', color: 'var(--ours)', dash: '4 3', width: 1.6, points: localMean('C') },
          { name: 'C2 (local)', color: 'var(--ours)', width: 2.6, points: localMean('C2') }];
        caption = 'Mean over the ten Round 3 topologies. Official checkpoints are retained best-feasible bounds; the 240-minute values are exact. Values above +1.0 (local audition phase) are drawn at the top edge.';
        UIFO.draw($('gap-topo'), { topology: E.topologies[E.seeds[1]] }, { tip });
        $('gap-topo').style.display = 'none';
        const rows = [['Rank 1', O.checkpoints['Rank 1'][240]], ['Rank 2', O.checkpoints['Rank 2'][240]], ['Rank 3', O.checkpoints['Rank 3'][240]],
          ['C2, local', d3.mean(cases, c => E.local.C2[c].best)], ['C, local', d3.mean(cases, c => E.local.C[c].best)], ['Us, official (N366)', O.checkpoints['Us (N366)'][240]]];
        $('gap-table').innerHTML = `<tr><th>Four-hour mean</th><td></td></tr>` + rows.map(([k, v]) => `<tr><th>${k}</th><td>${f3(v)}</td></tr>`).join('');
      } else {
        const c = view, seed = E.seeds[c];
        const pc = name => ({ name, marks: true, points: Object.entries(O.run_checkpoints[name][c] || {}).map(([m, v]) => [+m, v]).sort((a, b) => a[0] - b[0]) });
        series = [{ ...pc('Rank 1'), color: 'var(--rival)' }, { ...pc('Rank 2'), color: 'var(--rival2)', dash: '5 3' },
          { ...pc('Us (N366)'), color: 'var(--carrier)' },
          ...E.local.C2[c].curves.map((cu, i) => ({ name: `C2 seed ${i + 1}`, color: 'var(--ours)', width: 1.8, opacity: 0.9 - 0.3 * i, dash: i ? '4 3' : null, points: G.map((m, j) => [m, cu[j]]) }))];
        caption = `Round 3 case ${c}, topology ${seed}. Two local C2 seeds against official single-seed runs. Values above +1.4 are drawn at the top edge.`;
        $('gap-topo').style.display = '';
        const lib = designs.filter(d => d.seed === seed).sort((a, b) => a.loss - b.loss)[0];
        UIFO.draw($('gap-topo'), lib || { topology: E.topologies[seed] }, { tip });
        const r = O.runs;
        $('gap-table').innerHTML = `<tr><th>Topology</th><td>${E.topologies[seed]}</td></tr>` +
          [['Rank 1', r['Rank 1'][c]], ['Rank 2', r['Rank 2'][c]], ['C2 (mean of 2)', E.local.C2[c].best], ['C (mean of 2)', E.local.C[c].best], ['Us, official', r['Us (N366)'][c]]]
            .map(([k, v]) => `<tr><th>${k}</th><td>${f3(v)}</td></tr>`).join('') +
          (lib ? `<tr><th>Deepest library design here</th><td>${f3(lib.loss)}</td></tr>` : '');
      }
      Charts.anytime($('gap-svg'), series, { yMax: view === 'all' ? 1.0 : 1.4 });
      $('gap-cap').textContent = caption;
    };
    seg($('gap-seg'), [['all', 'All ten cases'], ...cases.map(c => [c, `Case ${c}`])], 'all', v => { view = v; draw(); });
    onResize(draw);
  }

  /* 3. Evolution */
  const S = CONTENT.stages;
  let stage = S.findIndex(s => s.id === 'c2');
  const rail = $('evo-rail');
  S.forEach((s, i) => {
    const li = document.createElement('li'), b = document.createElement('button');
    b.type = 'button'; b.innerHTML = `<span class="d">${s.date}</span><span>${s.name}</span>`;
    b.addEventListener('click', () => { stage = i; showStage(); });
    li.appendChild(b); rail.appendChild(li);
  });
  function showStage() {
    const s = S[stage];
    [...rail.querySelectorAll('button')].forEach((b, i) => b.setAttribute('aria-current', String(i === stage)));
    const label = { official: 'Official', kept: 'Kept', dropped: 'Dropped', open: 'Current default' }[s.status];
    $('evo-card').innerHTML = `<span class="pill ${s.status}">${label}</span>
      <h3 style="margin-top:8px">${s.name}</h3>
      ${s.value != null ? `<p class="stat">${f3(s.value)}<small>${s.kind === 'delta' ? 'paired difference' : s.kind === 'official' ? 'official mean loss' : 'local mean loss'}</small></p>` : ''}
      <p class="note" style="margin-bottom:10px">${s.metric}</p>
      <p><b>What changed.</b> ${s.what}</p><p><b>What we learned.</b> ${s.learned}</p>
      ${s.clip ? `<video src="media/${s.clip}.mp4" controls muted playsinline preload="metadata" aria-label="Explainer clip: ${s.name}"></video>` : ''}`;
    drawEvo();
  }
  function drawEvo() {
    const F = Charts.frame($('evo-svg'), 260, { t: 16, r: 16, b: 60, l: 46 });
    const pts = S.filter(s => s.value != null && s.kind !== 'delta');
    const x = d3.scalePoint().domain(S.map(s => s.id)).range([0, F.iw]).padding(0.4);
    const y = d3.scaleLinear().domain([-0.6, 0.95]).range([F.ih, 0]);
    Charts.axes(F, x, y, { xFmt: id => S.find(s => s.id === id).short, yLabel: 'mean loss' });
    F.g.selectAll('.ax text').filter(function () { return this.parentNode.parentNode.getAttribute('transform'); })
      .attr('transform', 'rotate(-35)').attr('text-anchor', 'end').attr('dx', '-4').attr('dy', '6');
    F.g.append('line').attr('class', 'zero').attr('x1', 0).attr('x2', F.iw).attr('y1', y(0)).attr('y2', y(0));
    [['Rank 1 (R3)', -0.540], ['Rank 2 (R3)', -0.444]].forEach(([n, v]) => {
      F.g.append('line').attr('x1', 0).attr('x2', F.iw).attr('y1', y(v)).attr('y2', y(v)).attr('stroke', 'var(--rival)').attr('stroke-dasharray', '6 4').attr('opacity', 0.7);
      F.g.append('text').attr('class', 'lbl-m').attr('x', F.iw).attr('y', y(v) - 4).attr('text-anchor', 'end').text(n);
    });
    F.g.selectAll('circle').data(pts).join('circle').attr('cx', s => x(s.id)).attr('cy', s => y(s.value)).attr('r', s => s.id === S[stage].id ? 7 : 5)
      .attr('fill', s => s.kind === 'official' ? 'var(--rival)' : 'var(--surface)').attr('stroke', s => s.kind === 'official' ? 'var(--rival)' : 'var(--ours)').attr('stroke-width', 2)
      .style('cursor', 'pointer').on('click', (e, s) => { stage = S.indexOf(s); showStage(); })
      .on('mousemove', (e, s) => tip(e, `<b>${s.name}</b><br>${s.metric}`)).on('mouseleave', () => tip(null));
  }
  showStage();
  redraws.push(drawEvo);

  /* 4. Atlas */
  const yModes = designs.some(d => d.has)
    ? [['hot', 'Arms above 1 MW'], ['pmax', 'Strongest arm (MW)'], ['light', 'Light mirrors (< 1 kg)'], ['km', '4 km spaces']]
    : [['light', 'Light mirrors (< 1 kg)'], ['km', '4 km spaces']];
  let yMode = yModes[0][0], onlySeries = false, picked = deep || designs[0];
  const yVal = d => yMode === 'hot' ? (d.an ? d.an.hot.length : null) : yMode === 'pmax' ? (d.an ? d3.max(d.an.legs, l => l.P) / 1000 : null) : yMode === 'light' ? d.light : d.km;
  function inspect(d) {
    picked = d;
    const a = UIFO.draw($('insp-svg'), d, { tip });
    const legs = a ? a.hot.sort((p, q) => q.P - p.P) : [];
    $('insp-body').innerHTML = `<h3>T${d.seed}</h3><p class="mono small" style="margin:2px 0 8px">${d.topology}</p>
      <table class="kv"><tr><th>Library loss</th><td>${f3(d.loss)}</td></tr><tr><th>Recomputed from raw parameters</th><td>${d.recomputed == null ? 'not recomputed' : f3(d.recomputed)}</td></tr>
      <tr><th>Feasible</th><td>${d.feasible == null ? '—' : d.feasible ? 'yes' : 'no'}</td></tr>
      ${a ? `<tr><th>Arms above 1 MW</th><td>${a.hot.length}</td></tr>` + legs.slice(0, 4).map(l => `<tr><th>&nbsp;&nbsp;${l.a} ↔ ${l.b}</th><td>${UIFO.fmtP(l.P)} · ${UIFO.fmtLen(l.L)}</td></tr>`).join('') +
        `<tr><th>Circulator joining two hot arms</th><td>${a.series.length ? a.series.map(c => 'cell ' + c).join(', ') : 'none'}</td></tr>` : ''}
      <tr><th>Light mirrors (< 1 kg)</th><td>${d.light}</td></tr></table>
      <p class="note" style="margin-top:8px;overflow-wrap:anywhere">Source run: <code>${d.source}</code></p>`;
    drawAtlas();
  }
  function drawAtlas() {
    const list = designs.filter(d => yVal(d) != null && (!onlySeries || (d.an && d.an.series.length)));
    $('atlas-count').textContent = `${list.length} of ${designs.length} designs`;
    const F = Charts.frame($('atlas-svg'), 380, { t: 16, r: 16, b: 40, l: 46 });
    const x = d3.scaleLinear().domain([d3.min(designs, d => d.loss) - 0.02, Math.max(0, d3.max(designs, d => d.loss)) + 0.02]).range([0, F.iw]);
    const ys = list.map(yVal), discrete = yMode !== 'pmax';
    const y = d3.scaleLinear().domain([0, (d3.max(ys) || 1) + (discrete ? 0.6 : 0.2)]).range([F.ih, 0]);
    Charts.axes(F, x, y, { xLabel: 'loss (lower is deeper)', yLabel: yModes.find(m => m[0] === yMode)[1], yFmt: discrete ? d3.format('d') : d => d.toFixed(1), yTicks: discrete ? Math.min(6, d3.max(ys) + 1) : 5 });
    const jit = d => discrete ? ((d.id * 7919) % 100 / 100 - 0.5) * 0.5 : 0;
    F.g.selectAll('circle').data(list).join('circle').attr('class', 'pt')
      .attr('cx', d => x(d.loss)).attr('cy', d => y(yVal(d) + jit(d))).attr('r', d => d === picked ? 6.5 : 3.6)
      .attr('fill', d => d.an && d.an.series.length ? 'var(--carrier)' : 'var(--ours)').attr('fill-opacity', d => d === picked ? 1 : 0.55)
      .attr('stroke', d => d === picked ? 'var(--ink)' : 'none').attr('stroke-width', 2)
      .on('click', (e, d) => inspect(d))
      .on('mousemove', (e, d) => tip(e, `<b>T${d.seed}</b> · ${f3(d.loss)}<br>${d.topology}`)).on('mouseleave', () => tip(null));
    const withS = designs.filter(d => d.an && d.an.series.length), without = designs.filter(d => d.an && !d.an.series.length);
    $('atlas-cap').textContent = designs.some(d => d.has)
      ? `Red: a circulator joins two arms above 1 MW (${withS.length} of ${designs.length} designs, median loss ${f3(d3.median(withS, d => d.loss))}). ` +
        `Teal: no such circulator (${without.length} designs, median ${f3(d3.median(without, d => d.loss))}). The library is selected for depth, so this is an association, not a controlled test. Click a point to inspect it.`
      : 'Click a point to inspect it; hover elements in the grid for parameters.';
  }
  function drawArms() {
    const withP = designs.filter(d => d.an);
    if (!withP.length) { $('arms-svg').style.display = 'none'; $('arms-cap').textContent = ''; return; }
    const groups = d3.groups(withP, d => Math.min(3, d.an.strong.length)).sort((a, b) => a[0] - b[0]);
    const F = Charts.frame($('arms-svg'), 240, { t: 16, r: 16, b: 40, l: 120 });
    const x = d3.scaleLinear().domain(d3.extent(withP, d => d.loss)).nice().range([0, F.iw]);
    const y = d3.scaleBand().domain(groups.map(g => g[0])).range([0, F.ih]).padding(0.3);
    F.g.append('g').attr('class', 'ax').attr('transform', `translate(0,${F.ih})`).call(d3.axisBottom(x).ticks(6).tickFormat(f2));
    groups.forEach(([k, ds]) => {
      const yy = y(k) + y.bandwidth() / 2, med = d3.median(ds, d => d.loss);
      F.g.append('text').attr('class', 'lbl').attr('x', -10).attr('y', yy + 4).attr('text-anchor', 'end').text(`${k}${k === 3 ? '+' : ''} arms ≥ 3 MW (n=${ds.length})`);
      F.g.selectAll(null).data(ds).join('circle').attr('cx', d => x(d.loss)).attr('cy', d => yy + ((d.id * 7919) % 100 / 100 - 0.5) * y.bandwidth() * 0.8)
        .attr('r', 2.6).attr('fill', 'var(--ours)').attr('fill-opacity', 0.45);
      F.g.append('line').attr('x1', x(med)).attr('x2', x(med)).attr('y1', y(k)).attr('y2', y(k) + y.bandwidth()).attr('stroke', 'var(--carrier)').attr('stroke-width', 2.5);
      F.g.append('text').attr('class', 'lbl-mono').attr('x', x(med) + 5).attr('y', y(k) + 10).text(`median ${f3(med)}`);
    });
    $('arms-cap').textContent = `Loss against the number of arms carrying at least 3 MW, for all ${withP.length} recomputed library designs. The red tick is the median. ` +
      'The median falls with each added arm, as the series-arm reading predicts, but the spread within each group is wide: arm count is one lever, not the whole story.';
  }
  if (designs.length) {
    seg($('atlas-y'), yModes, yMode, v => { yMode = v; drawAtlas(); });
    $('atlas-series').disabled = !designs.some(d => d.has);
    $('atlas-series').addEventListener('change', e => { onlySeries = e.target.checked; drawAtlas(); });
    inspect(picked);
    redraws.push(drawAtlas); onResize(drawArms);
  } else {
    $('atlas-cap').textContent = 'Atlas data did not load.';
  }

  /* 5. Physics ablations */
  const cases5 = Object.keys(CONTENT.ablations);
  let abCase = cases5[0], abRow = 1;
  function drawAbl() {
    const rows = CONTENT.ablations[abCase], base = rows[0], alt = rows[abRow];
    const list = $('abl-list'); list.innerHTML = '';
    rows.forEach((r, i) => {
      if (!i) return;
      const li = document.createElement('li'), b = document.createElement('button');
      b.type = 'button'; b.setAttribute('aria-pressed', String(i === abRow));
      b.innerHTML = `<span>${r.name}</span><span class="v">${f3(r.loss)}</span>`;
      b.addEventListener('click', () => { abRow = i; drawAbl(); });
      li.appendChild(b); list.appendChild(li);
    });
    Charts.bands($('abl-svg'), CONTENT.bands, base.bands, alt.bands, alt.name);
    $('abl-cap').textContent = `Teal: design as found (${f3(base.loss)}). Red: ${alt.name} (${f3(alt.loss)}). ${CONTENT.ablationNotes[abCase]}`;
  }
  seg($('abl-case'), cases5.map(c => [c, c]), abCase, v => { abCase = v; abRow = 1; drawAbl(); });
  onResize(drawAbl);

  /* 6. Locks */
  onResize(() => Charts.hbars($('locks-svg'), CONTENT.locks));

  /* 7. Panels */
  if (E) {
    let pi = 0;
    const rule = { 'L − C2': 'Rule: ship L if the topology-level posterior of L − C2 is ≤ 0 (prior N(0, 0.04²)), no failures.',
      'R − C2': 'Rule: posterior ≤ −0.010 and P(improvement) ≥ 0.80. R reached 0.73: not promoted.',
      'H − C2': 'Rule as for R. H led by −0.045 at two hours, then eroded: not promoted.',
      'J − C2': 'Harmful: P(improvement) 0.008. Rejected.',
      'C2 − C': 'C2 kept as comparator; the difference is unresolved.' };
    const drawPanel = () => {
      const p = E.panels[pi], s = E.summary[{ 'L − C2': 'L pooled - C2', 'R − C2': 'R - C2', 'H − C2': 'H - C2', 'J − C2': 'J - C2', 'C2 − C': 'C2 - C' }[p.name]];
      Charts.delta($('panel-svg'), p.series, p.name);
      Charts.dots($('panel-dots'), p.endpoint);
      $('panel-cap').textContent = `${p.change}. ${p.pairs} matched four-hour pairs on ${s.topologies} topologies. Endpoint ${f3(s.mean)} ± ${s.se.toFixed(3)} SE; ` +
        `posterior ${f3(s.posterior)}, P(improvement) ${s.probability.toFixed(2)}. ${rule[p.name]}`;
    };
    seg($('panel-seg'), E.panels.map((p, i) => [i, p.name]), 0, v => { pi = v; drawPanel(); });
    onResize(drawPanel);
  }

  /* 8, 9 */
  $('ledger').innerHTML = CONTENT.ledger.map(l => `<article><h4>${l.title}</h4><p class="h">${l.horizon}</p><p class="r">${l.result}</p><p style="margin:6px 0 0">${l.text}</p></article>`).join('');
  $('receipts').innerHTML = CONTENT.receipts.map(([k, v]) => `<div><span>${k}</span><code>${v}</code></div>`).join('') +
    (A ? (() => { const off = designs.filter(d => d.recomputed != null && Math.abs(d.loss - d.recomputed) > 1e-3);
      return `<div><span>Atlas check</span><code>${A.recomputed} of ${A.designs} designs recomputed on ${A.topologies} grids; ${A.designs - off.length} match the stored loss within 1e-3, ` +
        `${off.length} differ by up to ${A.max_abs_recompute_error.toFixed(4)} (${[...new Set(off.map(d => 'T' + d.seed))].join(', ')})</code></div>`; })() : '');

  let raf;
  addEventListener('resize', () => { cancelAnimationFrame(raf); raf = requestAnimationFrame(() => redraws.forEach(f => f())); });
})();

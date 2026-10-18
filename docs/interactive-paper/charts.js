/* Chart helpers drawn with d3 at the container's real width, so labels stay legible on phones. */
const Charts = (() => {
  const tipEl = () => document.getElementById('tip');
  function tip(e, html) {
    const t = tipEl();
    if (!e) { t.hidden = true; return; }
    t.innerHTML = html; t.hidden = false;
    const w = t.offsetWidth, h = t.offsetHeight;
    let x = e.clientX + 14, y = e.clientY + 14;
    if (x + w > innerWidth - 8) x = e.clientX - w - 14;
    if (y + h > innerHeight - 8) y = e.clientY - h - 14;
    t.style.left = `${Math.max(8, x)}px`; t.style.top = `${Math.max(8, y)}px`;
  }

  function frame(el, height, m = { t: 14, r: 16, b: 34, l: 46 }) {
    const W = Math.max(280, el.parentNode.clientWidth || 640);
    const svg = d3.select(el).attr('viewBox', `0 0 ${W} ${height}`).attr('width', W).attr('height', height);
    svg.selectAll('*').remove();
    return { svg, W, H: height, m, iw: W - m.l - m.r, ih: height - m.t - m.b, g: svg.append('g').attr('transform', `translate(${m.l},${m.t})`) };
  }
  const f3 = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(3);
  const f2 = v => (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(2);

  function axes(F, x, y, { xTicks, yTicks, xFmt, yFmt, xLabel, yLabel } = {}) {
    F.g.append('g').attr('class', 'ax').selectAll('line').data(y.ticks(yTicks || 5)).join('line')
      .attr('class', 'gridline').attr('x1', 0).attr('x2', F.iw).attr('y1', d => y(d)).attr('y2', d => y(d));
    const xa = d3.axisBottom(x).tickSizeOuter(0);
    if (xTicks) xa.tickValues(xTicks);
    if (xFmt) xa.tickFormat(xFmt);
    F.g.append('g').attr('class', 'ax').attr('transform', `translate(0,${F.ih})`).call(xa);
    F.g.append('g').attr('class', 'ax').call(d3.axisLeft(y).ticks(yTicks || 5).tickFormat(yFmt || (d => f2(d))).tickSizeOuter(0)).select('.domain').remove();
    if (xLabel) F.g.append('text').attr('class', 'lbl-m').attr('x', F.iw).attr('y', F.ih + 30).attr('text-anchor', 'end').text(xLabel);
    if (yLabel) F.g.append('text').attr('class', 'lbl-m').attr('x', 0).attr('y', -4).text(yLabel);
  }

  function anytime(el, series, { yMax = 1.0, yMin } = {}) {
    const F = frame(el, 360, { t: 18, r: 92, b: 36, l: 46 });
    const x = d3.scaleLog().domain([1, 240]).range([0, F.iw]);
    const all = series.flatMap(s => s.points.map(p => p[1])).filter(v => v != null);
    const lo = yMin ?? Math.min(-0.1, d3.min(all)) - 0.05;
    const y = d3.scaleLinear().domain([lo, yMax]).range([F.ih, 0]).nice();
    axes(F, x, y, { xTicks: [1, 2, 5, 15, 30, 60, 120, 240], xFmt: d => d, xLabel: 'scored minutes (log scale)', yLabel: 'best feasible loss' });
    F.g.append('line').attr('class', 'zero').attr('x1', 0).attr('x2', F.iw).attr('y1', y(0)).attr('y2', y(0));
    F.g.append('text').attr('class', 'lbl-m').attr('x', 4).attr('y', y(0) - 4).text('Voyager');
    const clip = v => Math.min(v, y.domain()[1]);
    const labels = [];
    series.forEach(s => {
      const pts = s.points.filter(p => p[1] != null);
      if (!pts.length) return;
      const line = d3.line().x(p => x(p[0])).y(p => y(clip(p[1])));
      F.g.append('path').attr('d', line(pts)).attr('fill', 'none').attr('stroke', s.color)
        .attr('stroke-width', s.width || 2).attr('stroke-dasharray', s.dash || null).attr('opacity', s.opacity || 1);
      if (s.marks) F.g.append('g').selectAll('circle').data(pts).join('circle')
        .attr('cx', p => x(p[0])).attr('cy', p => y(clip(p[1]))).attr('r', 3.2).attr('fill', s.color)
        .on('mousemove', (e, p) => tip(e, `<b>${s.name}</b><br>${p[0]} min: ${f3(p[1])}`)).on('mouseleave', () => tip(null));
      if (s.label !== false) labels.push({ name: s.name, color: s.color, y: y(clip(pts[pts.length - 1][1])) });
    });
    labels.sort((a, b) => a.y - b.y);
    for (let i = 1; i < labels.length; i++) labels[i].y = Math.max(labels[i].y, labels[i - 1].y + 13);
    labels.forEach(l => F.g.append('text').attr('class', 'lbl').attr('x', F.iw + 6).attr('y', l.y + 4).attr('fill', l.color).style('fill', l.color).text(l.name));
    const hover = F.g.append('rect').attr('width', F.iw).attr('height', F.ih).attr('fill', 'transparent');
    hover.on('mousemove', e => {
      const [mx] = d3.pointer(e), t = x.invert(mx);
      const rows = series.map(s => {
        const p = s.points.filter(q => q[1] != null && q[0] <= t).pop();
        return p ? `${s.name}: ${f3(p[1])} <span style="opacity:.7">(${p[0]} min)</span>` : null;
      }).filter(Boolean);
      tip(e, `<b>${t.toFixed(t < 10 ? 1 : 0)} min</b><br>${rows.join('<br>')}`);
    }).on('mouseleave', () => tip(null)).lower();
  }

  function delta(el, series, label) {
    const F = frame(el, 300, { t: 18, r: 16, b: 36, l: 50 });
    const x = d3.scaleLog().domain([1, 240]).range([0, F.iw]);
    const pts = series.filter(p => p[1] != null && isFinite(p[1]));
    const ext = d3.extent(pts.flatMap(p => [p[1] - 1.96 * p[2], p[1] + 1.96 * p[2]]));
    const y = d3.scaleLinear().domain([Math.min(ext[0], -0.05), Math.max(ext[1], 0.05)]).range([F.ih, 0]).nice();
    axes(F, x, y, { xTicks: [1, 2, 5, 10, 30, 60, 120, 240], xFmt: d => d, xLabel: 'scored minutes (log scale)', yLabel: `${label}, mean ± 1.96 SE` });
    F.g.append('path').datum(pts).attr('fill', 'var(--ours-soft)').attr('opacity', 0.8)
      .attr('d', d3.area().x(p => x(p[0])).y0(p => y(p[1] - 1.96 * p[2])).y1(p => y(p[1] + 1.96 * p[2])));
    F.g.append('line').attr('class', 'zero').attr('x1', 0).attr('x2', F.iw).attr('y1', y(0)).attr('y2', y(0));
    F.g.append('path').datum(pts).attr('fill', 'none').attr('stroke', 'var(--ours)').attr('stroke-width', 2.2)
      .attr('d', d3.line().x(p => x(p[0])).y(p => y(p[1])));
    F.g.selectAll('circle').data(pts).join('circle').attr('cx', p => x(p[0])).attr('cy', p => y(p[1])).attr('r', 3).attr('fill', 'var(--ours)')
      .on('mousemove', (e, p) => tip(e, `<b>${p[0]} min</b><br>${f3(p[1])} ± ${(1.96 * p[2]).toFixed(3)}`)).on('mouseleave', () => tip(null));
    const end = pts[pts.length - 1];
    F.g.append('text').attr('class', 'lbl-mono').attr('x', x(end[0]) - 4).attr('y', y(end[1]) - 10).attr('text-anchor', 'end').text(f3(end[1]));
  }

  function dots(el, endpoints) {
    const F = frame(el, 300, { t: 18, r: 12, b: 36, l: 50 });
    const x = d3.scaleBand().domain(endpoints.map((_, i) => i)).range([0, F.iw]).padding(0.3);
    const ext = d3.extent(endpoints, d => d.delta);
    const y = d3.scaleLinear().domain([Math.min(ext[0], -0.05), Math.max(ext[1], 0.05)]).range([F.ih, 0]).nice();
    axes(F, d3.scaleLinear().range([0, F.iw]), y, { xTicks: [], yLabel: 'endpoint Δ per topology' });
    F.g.append('line').attr('class', 'zero').attr('x1', 0).attr('x2', F.iw).attr('y1', y(0)).attr('y2', y(0));
    F.g.selectAll('line.stem').data(endpoints).join('line').attr('class', 'stem')
      .attr('x1', (_, i) => x(i) + x.bandwidth() / 2).attr('x2', (_, i) => x(i) + x.bandwidth() / 2)
      .attr('y1', y(0)).attr('y2', d => y(d.delta)).attr('stroke', d => d.delta < 0 ? 'var(--ours)' : 'var(--carrier)').attr('stroke-width', 1.4);
    F.g.selectAll('circle').data(endpoints).join('circle').attr('cx', (_, i) => x(i) + x.bandwidth() / 2).attr('cy', d => y(d.delta))
      .attr('r', 3.4).attr('fill', d => d.delta < 0 ? 'var(--ours)' : 'var(--carrier)')
      .on('mousemove', (e, d) => tip(e, `topology ${d.topology}<br>Δ ${f3(d.delta)} (${d.n} seed${d.n > 1 ? 's' : ''})`)).on('mouseleave', () => tip(null));
    const wins = endpoints.filter(d => d.delta < 0).length;
    F.g.append('text').attr('class', 'lbl-m').attr('x', 0).attr('y', F.ih + 18).text(`${wins} / ${endpoints.length} topologies favour the candidate`);
  }

  function bands(el, names, base, alt, altName) {
    const F = frame(el, 300, { t: 18, r: 12, b: 40, l: 46 });
    const x0 = d3.scaleBand().domain(names).range([0, F.iw]).padding(0.25);
    const x1 = d3.scaleBand().domain(['base', 'alt']).range([0, x0.bandwidth()]).padding(0.1);
    const vals = base.concat(alt || []);
    const y = d3.scaleLinear().domain([Math.min(-0.8, d3.min(vals)), Math.max(0.2, d3.max(vals))]).range([F.ih, 0]).nice();
    axes(F, x0, y, { yLabel: 'band loss (log10 noise / Voyager)' });
    F.g.append('line').attr('class', 'zero').attr('x1', 0).attr('x2', F.iw).attr('y1', y(0)).attr('y2', y(0));
    const rows = names.map((n, i) => ({ n, base: base[i], alt: alt ? alt[i] : null }));
    const bar = (key, color, label) => F.g.append('g').selectAll('rect').data(rows.filter(r => r[key] != null)).join('rect')
      .attr('x', r => x0(r.n) + x1(key)).attr('width', x1.bandwidth())
      .attr('y', r => y(Math.max(0, r[key]))).attr('height', r => Math.abs(y(r[key]) - y(0))).attr('fill', color)
      .on('mousemove', (e, r) => tip(e, `<b>${r.n}</b><br>${label}: ${f2(r[key])}`)).on('mouseleave', () => tip(null));
    bar('base', 'var(--ours)', 'design as found');
    if (alt) bar('alt', 'var(--carrier)', altName);
  }

  function hbars(el, rows) {
    const F = frame(el, 46 * rows.length + 40, { t: 10, r: 70, b: 30, l: 150 });
    const x = d3.scaleLinear().domain([0, 0.7]).range([0, F.iw]);
    const y = d3.scaleBand().domain(rows.map(r => r.origin)).range([0, F.ih]).padding(0.35);
    F.g.append('g').attr('class', 'ax').attr('transform', `translate(0,${F.ih})`).call(d3.axisBottom(x).ticks(5).tickFormat(d3.format('.0%')));
    F.g.selectAll('rect').data(rows).join('rect').attr('x', 0).attr('y', r => y(r.origin)).attr('height', y.bandwidth())
      .attr('width', r => x(r.locked / r.slots)).attr('fill', (r, i) => i === 0 ? 'var(--carrier)' : 'var(--grey)');
    F.g.selectAll('text.o').data(rows).join('text').attr('class', 'lbl').attr('x', -8).attr('y', r => y(r.origin) + y.bandwidth() / 2 + 4)
      .attr('text-anchor', 'end').text(r => r.origin);
    F.g.selectAll('text.v').data(rows).join('text').attr('class', 'lbl-mono').attr('x', r => x(r.locked / r.slots) + 6)
      .attr('y', r => y(r.origin) + y.bandwidth() / 2 + 4).text(r => `${r.locked} / ${r.slots}`);
  }

  return { tip, frame, axes, anytime, delta, dots, bands, hbars, f2, f3 };
})();

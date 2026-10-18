/* UIFO 3x3 grid renderer: decodes a topology string and draws cells, mirrors and spaces.
   Space power is the smaller carrier power of its two end mirrors (kW), traced offline. */
const UIFO = (() => {
  const U = 72, PAD = 22, H = U * 0.32, SIZE = 5 * U + 2 * PAD;
  const ORIENT = ['left', 'right', 'top', 'bottom'];
  const BND_POS = ['01', '02', '03', '10', '14', '20', '24', '30', '34', '41', '42', '43'];
  const BND_NAME = { L: 'Laser', S: 'Squeezer', D: 'Detector', H: 'Balanced homodyne' };
  const HOT_KW = 1000, STRONG_KW = 3000, LINK_KW = 1;

  function decode(topology) {
    const m = /^([A-H]{9})-([LSDH]{12})$/.exec((topology || '').trim().toUpperCase());
    if (!m) return null;
    const centers = {}, bounds = {};
    let k = 0;
    for (let X = 1; X <= 3; X++) for (let Y = 1; Y <= 3; Y++) {
      const ch = m[1][k++], i = 'ABCDEFGH'.indexOf(ch);
      centers[`${X}${Y}`] = { ch, kind: i < 4 ? 'bs' : 'dbs', orient: ORIENT[i % 4] };
    }
    BND_POS.forEach((p, i) => { bounds[p] = m[2][i]; });
    return { centers, bounds, string: `${m[1]}-${m[2]}` };
  }

  const pos = (r, c) => [PAD + c * U + U / 2, PAD + r * U + U / 2];
  function mirrorXY(name) {
    let m = /^m(l|r|t|b)(\d)(\d)$/.exec(name);
    if (m) {
      const [x, y] = pos(+m[2], +m[3]);
      return { l: [x - H, y, 'v'], r: [x + H, y, 'v'], t: [x, y - H, 'h'], b: [x, y + H, 'h'] }[m[1]];
    }
    m = /^m(\d)(\d)$/.exec(name);
    const r = +m[1], c = +m[2], [x, y] = pos(r, c);
    if (r === 0) return [x, y + H, 'h'];
    if (r === 4) return [x, y - H, 'h'];
    if (c === 0) return [x + H, y, 'v'];
    return [x - H, y, 'v'];
  }

  function spaces() {
    const out = [];
    for (let X = 1; X <= 3; X++) for (let Y = 1; Y <= 2; Y++)
      out.push({ a: `mr${X}${Y}`, b: `ml${X}${Y + 1}`, len: `mr1${Y}_ml1${Y + 1}`, cells: [`${X}${Y}`, `${X}${Y + 1}`] });
    for (let X = 1; X <= 2; X++) for (let Y = 1; Y <= 3; Y++)
      out.push({ a: `mb${X}${Y}`, b: `mt${X + 1}${Y}`, len: `mt${X + 1}1_mb${X}1`, cells: [`${X}${Y}`, `${X + 1}${Y}`] });
    for (let Y = 1; Y <= 3; Y++) {
      out.push({ a: `m0${Y}`, b: `mt1${Y}`, len: `m0${Y}_mt1${Y}`, cells: [`1${Y}`] });
      out.push({ a: `mb3${Y}`, b: `m4${Y}`, len: `mb3${Y}_m4${Y}`, cells: [`3${Y}`] });
    }
    for (let X = 1; X <= 3; X++) {
      out.push({ a: `m${X}0`, b: `ml${X}1`, len: `m${X}0_ml${X}1`, cells: [`${X}1`] });
      out.push({ a: `mr${X}3`, b: `m${X}4`, len: `mr${X}3_m${X}4`, cells: [`${X}3`] });
    }
    return out;
  }
  const SPACES = spaces();

  function analyze(design) {
    const pw = design.power_kw || {}, par = design.params || {};
    const legs = SPACES.map(s => ({
      ...s, P: Math.min(pw[s.a] || 0, pw[s.b] || 0), L: (par[s.len] || {}).length,
    }));
    const hot = legs.filter(l => l.P >= HOT_KW), strong = legs.filter(l => l.P >= STRONG_KW);
    const topo = decode(design.topology);
    // A circulator cell joins two hot arms when both arms end on that cell or on a neighbour
    // it reaches through an interior space carrying at least 1 kW (the arm cavities' feed).
    const near = cell => new Set([cell, ...legs.filter(l => l.cells.length === 2 && l.P >= LINK_KW && l.cells.includes(cell))
      .flatMap(l => l.cells)]);
    const series = Object.entries(topo.centers).filter(([cell, c]) => {
      if (c.kind !== 'dbs') return false;
      const reach = near(cell);
      return hot.filter(l => l.cells.some(x => reach.has(x))).length >= 2;
    }).map(([cell]) => cell);
    const light = Object.keys(par).filter(k => k.endsWith('sus') && par[k].mass < 1).map(k => k.slice(0, -3));
    return { legs, hot, strong, series, light, topo };
  }

  function fmtLen(L) { return L == null ? '—' : L >= 1000 ? `${(L / 1000).toFixed(2)} km` : `${L.toFixed(1)} m`; }
  function fmtP(kw) { return kw >= 1000 ? `${(kw / 1000).toFixed(2)} MW` : `${kw.toFixed(1)} kW`; }
  const tune = t => ((((t + 90) % 180) + 180) % 180 - 90);

  let uid = 0;
  function draw(svgEl, design, opts = {}) {
    const svg = d3.select(svgEl).attr('viewBox', `0 0 ${SIZE} ${SIZE}`);
    svg.selectAll('*').remove();
    const topo = decode(design.topology);
    if (!topo) return null;
    const a = design.power_kw ? analyze(design) : null;
    const par = design.params || {}, pw = design.power_kw || {};
    const id = `glow${++uid}`;
    svg.append('defs').html(`<filter id="${id}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3.2"/></filter>`);
    const tip = opts.tip || (() => {});
    const g = svg.append('g');

    for (let r = 0; r <= 4; r++) for (let c = 0; c <= 4; c++) {
      if ((r === 0 || r === 4) && (c === 0 || c === 4)) continue;
      const [x, y] = pos(r, c);
      g.append('rect').attr('class', 'cell').attr('x', x - U / 2 + 3).attr('y', y - U / 2 + 3).attr('width', U - 6).attr('height', U - 6).attr('rx', 4);
    }
    const legs = a ? a.legs : SPACES;
    const width = P => P == null ? 1.6 : 1.2 + 2.3 * Math.log10(1 + P / 60);
    legs.forEach(s => {
      const [x1, y1] = mirrorXY(s.a), [x2, y2] = mirrorXY(s.b);
      const P = a ? s.P : null, L = a ? s.L : (par[s.len] || {}).length;
      if (P != null && P >= STRONG_KW)
        g.append('line').attr('x1', x1).attr('y1', y1).attr('x2', x2).attr('y2', y2)
          .attr('stroke', 'var(--carrier)').attr('stroke-width', 9).attr('opacity', 0.45).attr('filter', `url(#${id})`);
      g.append('line').attr('class', `space${P != null && P >= HOT_KW ? ' hot' : ''}`)
        .attr('x1', x1).attr('y1', y1).attr('x2', x2).attr('y2', y2)
        .attr('stroke-width', width(P)).attr('opacity', P == null ? 0.6 : P >= HOT_KW ? 1 : 0.35 + 0.4 * Math.min(1, P / HOT_KW))
        .attr('stroke-dasharray', L != null && L < 1000 ? '3 3' : null);
      if (L != null && L >= 1000) {
        const mx = (x1 + x2) / 2, my = (y1 + y2) / 2, vert = x1 === x2;
        g.append('text').attr('class', 'lbl-m').attr('x', mx + (vert ? 6 : 0)).attr('y', my + (vert ? 3 : -6))
          .attr('text-anchor', vert ? 'start' : 'middle').style('font-size', '9px').text('4 km');
      }
      g.append('line').attr('class', 'hit').attr('x1', x1).attr('y1', y1).attr('x2', x2).attr('y2', y2)
        .attr('stroke', 'transparent').attr('stroke-width', 12)
        .on('mousemove', e => tip(e, `<b>${s.a} ↔ ${s.b}</b><br>length ${fmtLen(L)}${P != null ? `<br>carrier ${fmtP(P)}` : ''}`))
        .on('mouseleave', () => tip(null));
    });

    Object.entries(topo.centers).forEach(([cell, c]) => {
      const [x, y] = pos(+cell[0], +cell[1]);
      ['ml', 'mr', 'mt', 'mb'].forEach(mm => {
        const [mx, my] = mirrorXY(`${mm}${cell}`);
        g.append('line').attr('x1', x).attr('y1', y).attr('x2', mx).attr('y2', my).attr('stroke', 'var(--grey)').attr('stroke-width', 1).attr('opacity', 0.6);
      });
      const pc = pw[`center${cell}`] || 0, isSeries = a && a.series.includes(cell);
      const cg = g.append('g').attr('transform', `translate(${x},${y})`);
      if (c.kind === 'bs') {
        cg.append('rect').attr('class', 'bs-box').attr('x', -10).attr('y', -10).attr('width', 20).attr('height', 20).attr('rx', 2);
        const d = c.orient === 'left' || c.orient === 'right' ? 'M-8,8 L8,-8' : 'M-8,-8 L8,8';
        cg.append('path').attr('class', 'bs-diag').attr('d', d);
      } else {
        cg.append('circle').attr('class', 'dbs-ring').attr('r', 11).attr('stroke', isSeries ? 'var(--carrier)' : null).attr('stroke-width', isSeries ? 2.6 : null);
        cg.append('path').attr('class', 'dbs-arrow').attr('d', 'M-5,-3 A6,6 0 1,1 -3,5').attr('stroke', isSeries ? 'var(--carrier)' : null);
        cg.append('path').attr('d', 'M-6,2 L-3,6 L0,3').attr('fill', 'none').attr('stroke', isSeries ? 'var(--carrier)' : 'var(--ours)').attr('stroke-width', 1.4);
      }
      const t = { left: [-14, 0], right: [14, 0], top: [0, -14], bottom: [0, 14] }[c.orient];
      cg.append('circle').attr('cx', t[0]).attr('cy', t[1]).attr('r', 2).attr('fill', 'var(--ink)');
      const p = par[`center${cell}`] || {};
      cg.append('circle').attr('class', 'hit').attr('r', 14)
        .on('mousemove', e => tip(e, `<b>center${cell}</b> · ${c.ch} = ${c.kind === 'bs' ? 'beamsplitter' : 'directional beamsplitter'} (${c.orient})` +
          (p.reflectivity != null ? `<br>R ${p.reflectivity.toFixed(4)} · tuning ${tune(p.tuning).toFixed(3)}°` : '') +
          (a ? `<br>carrier ${fmtP(pc)}` : '') + (isSeries ? '<br>joins two hot arms' : '')))
        .on('mouseleave', () => tip(null));
    });

    const mirrors = [];
    Object.keys(topo.centers).forEach(cell => ['ml', 'mr', 'mt', 'mb'].forEach(mm => mirrors.push(`${mm}${cell}`)));
    BND_POS.forEach(p => mirrors.push(`m${p}`));
    mirrors.forEach(name => {
      const [x, y, o] = mirrorXY(name), p = par[name] || {}, R = p.reflectivity, mass = (par[`${name}sus`] || {}).mass;
      const len = 7;
      g.append('line').attr('class', 'mirror').attr('stroke-width', 3)
        .attr('x1', o === 'v' ? x : x - len).attr('x2', o === 'v' ? x : x + len)
        .attr('y1', o === 'v' ? y - len : y).attr('y2', o === 'v' ? y + len : y)
        .attr('opacity', R == null ? 0.5 : 0.15 + 0.85 * R);
      if (mass != null && mass < 1) g.append('circle').attr('class', 'lightmass').attr('cx', x + (o === 'v' ? 0 : 9)).attr('cy', y + (o === 'v' ? 10 : 0)).attr('r', 2.6);
      g.append('circle').attr('class', 'hit').attr('cx', x).attr('cy', y).attr('r', 8)
        .on('mousemove', e => tip(e, `<b>${name}</b>` + (R != null ? `<br>R ${R.toFixed(6)} · tuning ${tune(p.tuning).toFixed(4)}°<br>mass ${mass.toFixed(3)} kg` : '') +
          (a ? `<br>carrier ${fmtP(pw[name] || 0)}` : '')))
        .on('mouseleave', () => tip(null));
    });

    BND_POS.forEach(p => {
      const t = topo.bounds[p], [x, y] = pos(+p[0], +p[1]), q = par[`boundary${p}`] || {};
      const bx = g.append('g').attr('transform', `translate(${x},${y})`);
      if (t === 'S') bx.append('circle').attr('class', `bnd bnd-${t}`).attr('r', 11);
      else bx.append('rect').attr('class', `bnd bnd-${t}`).attr('x', -11).attr('y', -11).attr('width', 22).attr('height', 22).attr('rx', t === 'D' ? 11 : 2);
      bx.append('text').attr('class', `bnd-t ${t}`).text(t);
      let info = '';
      if (q.power != null) info = `<br>${q.power.toFixed(1)} W`;
      if (q.db != null) info = `<br>${q.db.toFixed(2)} dB at ${tune(q.angle).toFixed(1)}°`;
      bx.append('circle').attr('class', 'hit').attr('r', 13)
        .on('mousemove', e => tip(e, `<b>boundary${p}</b> · ${BND_NAME[t]}${info}`)).on('mouseleave', () => tip(null));
    });
    return a;
  }

  return { decode, draw, analyze, fmtLen, fmtP, HOT_KW, STRONG_KW };
})();

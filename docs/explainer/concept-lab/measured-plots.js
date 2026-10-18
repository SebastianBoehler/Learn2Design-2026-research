import { svgElement as s } from './plots.js';

const colors = ['#006f68', '#b65b2a', '#596fc0', '#8b5584'];
function text(svg, x, y, value, extra = {}) {
  const node = s('text', { x, y, 'font-size': 13, fill: '#33423e', ...extra });
  node.textContent = value; svg.append(node);
}
function line(svg, a, b, extra = {}) {
  svg.append(s('line', { x1: a[0], y1: a[1], x2: b[0], y2: b[1], stroke: '#b6c3bd', ...extra }));
}
export function measuredCurve(phase, until) {
  const svg = s('svg', { viewBox: '0 0 600 270', role: 'img', 'aria-label': 'Measured best feasible archive and sampled current batch loss over scored minutes' });
  const rows = phase.curve.filter(p => p.seconds <= until);
  const values = phase.curve.flatMap(p => [p.current, p.archive]).filter(Number.isFinite);
  if (!values.length) return svg;
  const lo = Math.min(...values), hi = Math.max(...values);
  const x = t => 64 + 505 * t / phase.seconds;
  const y = v => 215 - 177 * (v - lo) / (hi - lo || 1);
  line(svg, [64, 30], [64, 215]); line(svg, [64, 215], [570, 215]);
  for (let i = 0; i <= 4; i++) {
    const value = lo + (hi - lo) * i / 4;
    text(svg, 56, y(value) + 4, value.toFixed(3), { 'text-anchor': 'end' });
  }
  text(svg, 64, 241, '0'); text(svg, 568, 241, (phase.seconds / 60).toFixed(1), { 'text-anchor': 'end' });
  text(svg, 300, 261, 'scored minutes', { 'text-anchor': 'middle' });
  text(svg, 64, 18, 'loss · lower is better');
  phase.resets.filter(e => e.seconds <= until).forEach(e => {
    line(svg, [x(e.seconds), 35], [x(e.seconds), 215], { 'stroke-dasharray': '4 4' });
    text(svg, x(e.seconds) + 4, 48, `${Math.round(e.fraction * 100)}% reset`);
  });
  rows.forEach(p => {
    if (Number.isFinite(p.current)) svg.append(s('circle', { cx: x(p.seconds), cy: y(p.current), r: 1.8, fill: '#a0b8b2' }));
  });
  let path = '', previous = null;
  rows.forEach(p => {
    if (!Number.isFinite(p.archive)) return;
    path += previous === null ? `M${x(p.seconds)},${y(p.archive)}` : `H${x(p.seconds)}V${y(p.archive)}`;
    previous = p.archive;
  });
  svg.append(s('path', { d: path, fill: 'none', stroke: colors[0], 'stroke-width': 2.5 }));
  line(svg, [x(until), 30], [x(until), 215], { stroke: '#263c34', 'stroke-width': 1 });
  return svg;
}

export function snapshotPlot(projection, phase, until, angle) {
  const svg = s('svg', { viewBox: '0 0 600 370', role: 'img', 'aria-label': 'Measured sparse parameter snapshots projected onto PC1 and PC2 with measured loss as height. No trajectory or surface.' });
  const all = projection.points.filter(p => Number.isFinite(p.loss));
  const span = Math.max(1, ...all.flatMap(p => p.xy.map(Math.abs)));
  const losses = all.map(p => p.loss), lo = Math.min(...losses), hi = Math.max(...losses);
  const rad = angle * Math.PI / 180;
  const project = (x, y, z) => [300 + (x * Math.cos(rad) - y * Math.sin(rad)) * 157,
    265 + (x * Math.sin(rad) + y * Math.cos(rad)) * 52 - z * 190];
  const origin = project(-1, -1, 0);
  const axes = [[project(1, -1, 0), 'PC1'], [project(-1, 1, 0), 'PC2'], [project(-1, -1, 1), 'loss ↑']];
  axes.forEach(([end, label]) => { line(svg, origin, end); text(svg, end[0] + 5, end[1] - 5, label); });
  const shown = all.filter(p => p.phase === phase && p.seconds <= until);
  shown.forEach(p => {
    const xy = project(p.xy[0] / span, p.xy[1] / span, (p.loss - lo) / (hi - lo || 1));
    const mark = s(p.kind === 'start' ? 'circle' : 'rect', p.kind === 'start'
      ? { cx: xy[0], cy: xy[1], r: 8 }
      : { x: xy[0] - 9, y: xy[1] - 9, width: 18, height: 18 });
    mark.setAttribute('fill', p.feasible ? colors[p.chain % colors.length] : '#fff');
    mark.setAttribute('stroke', colors[p.chain % colors.length]); mark.setAttribute('stroke-width', '2');
    const title = s('title'); title.textContent = `${p.kind}, chain ${p.chain + 1}, ${p.seconds.toFixed(1)}s, loss ${p.loss.toFixed(6)}, feasible ${p.feasible}, PC1 ${p.xy[0].toFixed(3)}, PC2 ${p.xy[1].toFixed(3)}`;
    mark.append(title); svg.append(mark);
  });
  text(svg, 20, 345, `${shown.length} saved states · no path`);
  return svg;
}

export function physicalGraph(graph, selected, choose) {
  const svg = s('svg', { viewBox: '0 0 520 380', role: 'group', 'aria-label': 'Reconstructed physical component grid for topology 376' });
  const xy = node => [70 + node.column * 93, 30 + node.row * 77];
  graph.edges.forEach(([a, b]) => line(svg, xy(graph.nodes.find(n => n.id === a)), xy(graph.nodes.find(n => n.id === b)), { 'stroke-width': 2 }));
  const codes = { directional_beamsplitter: 'DBS', beamsplitter: 'BS', laser: 'L', squeezer: 'S', balanced_homodyne: 'H', detector: 'D' };
  graph.nodes.forEach(node => {
    const [x, y] = xy(node);
    const group = s('g', { role: 'button', tabindex: 0, 'aria-label': `Component ${node.id}: ${node.component}`, 'aria-pressed': node.id === selected });
    group.append(s('circle', { cx: x, cy: y, r: 22, fill: selected === node.id ? '#d5eae3' : '#fff', stroke: '#006f68', 'stroke-width': selected === node.id ? 3 : 1.5 }));
    text(group, x, y + 4, codes[node.component], { 'text-anchor': 'middle' });
    text(group, x, y + 37, node.id, { 'text-anchor': 'middle', 'font-size': 12 });
    group.addEventListener('click', () => choose(node.id));
    group.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choose(node.id); } });
    svg.append(group);
  });
  return svg;
}

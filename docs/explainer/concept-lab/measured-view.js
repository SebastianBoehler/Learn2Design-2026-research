import { element as e, unavailableEvidence } from './components.js';
import { measuredCurve, snapshotPlot, physicalGraph } from './measured-plots.js';

export function validateMeasured(data) {
  if (data.schema_version !== 1 || data.replay?.topology !== 376 || !Array.isArray(data.live) || !Array.isArray(data.provenance)) throw Error('Unsupported measured artifact');
  for (const phase of Object.values(data.replay.phases)) {
    let previous = -1, best = Infinity;
    if (!phase.curve.length || !(phase.seconds > 0)) throw Error('Empty measured phase');
    for (const row of phase.curve) {
      if (!Number.isFinite(row.seconds) || row.seconds < previous) throw Error('Invalid measured clock');
      if (row.archive !== null && (!Number.isFinite(row.archive) || row.archive > best)) throw Error('Invalid feasible archive');
      if (row.archive !== null) best = row.archive;
      previous = row.seconds;
    }
  }
  if (data.replay.projection.trajectory_available !== false) throw Error('Sparse replay cannot claim a trajectory');
  return data;
}
const fmt = n => Number.isFinite(n) ? n.toFixed(6) : 'not recorded';

export function measuredViewer(root) {
  let data, phaseName = 'local', fraction = 1, angle = 35, component = '11';
  const refresh = e('button', { text: 'Refresh local artifacts', attributes: { type: 'button' } });
  const status = e('p', { attributes: { role: 'status' } });
  const live = e('div'), replay = e('div');
  root.append(refresh, status, live, replay);
  function render() {
    const r = data.replay, phase = r.phases[phaseName];
    const selector = e('select', { attributes: { 'aria-label': 'Measured experiment phase' } },
      Object.keys(r.phases).map(name => e('option', { text: `${name} · ${r.phases[name].chains} chain(s)`, attributes: { value: name } })));
    selector.value = phaseName;
    selector.addEventListener('change', () => { phaseName = selector.value; render(); });
    const scrub = e('input', { attributes: { type: 'range', min: 0, max: 1000, value: Math.round(fraction * 1000), 'aria-label': 'Replay scored time' } });
    const rotate = e('input', { attributes: { type: 'range', min: -90, max: 90, value: angle, 'aria-label': 'Rotate measured snapshot projection' } });
    const pointDetails = e('ul', { className: 'measured-point-details' });
    const curveBox = e('div'), pointsBox = e('div'), readout = e('p', { className: 'measured-readout', attributes: { 'aria-live': 'polite' } });
    function draw() {
      const seconds = fraction * phase.seconds;
      const point = phase.curve.filter(p => p.seconds <= seconds).at(-1);
      curveBox.replaceChildren(measuredCurve(phase, seconds));
      pointsBox.replaceChildren(snapshotPlot(r.projection, phaseName, seconds, angle));
      pointDetails.replaceChildren(...r.projection.points.filter(p => p.phase === phaseName && p.seconds <= seconds).map(p => e('li', { text: `${p.kind} · chain ${p.chain + 1}: loss ${fmt(p.loss)} (${p.feasible ? 'feasible' : 'infeasible'}); PC1 ${p.xy[0].toFixed(2)}, PC2 ${p.xy[1].toFixed(2)}` })));
      readout.textContent = `${(seconds / 60).toFixed(1)} min · latest retained batch ${fmt(point?.current)} · protected archive ${fmt(point?.archive ?? phase.inherited_archive)} · ${point?.evaluations ?? 0} evaluations at last retained sample`;
    }
    scrub.addEventListener('input', () => { fraction = Number(scrub.value) / 1000; draw(); });
    rotate.addEventListener('input', () => { angle = Number(rotate.value); draw(); });
    const graphBox = e('div'), nodeInfo = e('p');
    function graph() {
      graphBox.replaceChildren(physicalGraph(r.topology_graph, component, id => { component = id; graph(); }));
      const node = r.topology_graph.nodes.find(n => n.id === component);
      nodeInfo.textContent = `${component}: ${node.component.replaceAll('_', ' ')}${node.orientation ? `, ${node.orientation} orientation` : ''}. Positions show grid connectivity; physical distances are not drawn to scale.`;
    }
    const variance = r.projection.explained_variance.map(v => (v * 100).toFixed(1));
    replay.replaceChildren(
      e('h3', { text: 'Replay EXP091 · topology 376' }),
      e('p', { text: 'A 12-minute prefix feeds matched 40-minute local and wide continuations. Local won this one pair; both tails inherit the prefix archive. Select a phase and scrub its own scored clock.' }),
      e('label', { text: 'Phase ' }, [selector]),
      e('label', { text: 'Scored time ' }, [scrub]), readout, curveBox,
      e('p', { text: 'Teal steps: exact archive improvements. Pale dots: sampled best feasible member of the current batch, not a single chain. Dashed lines: recorded archive reanchors and Adam resets. All archive improvements survive display thinning; intervening current batches are omitted.' }),
      e('div', { className: 'measured-grid' }, [
        e('section', {}, [e('h4', { text: 'Physical topology G' }), graphBox, nodeInfo,
          e('p', { text: 'BS: beamsplitter · DBS: directional beamsplitter · L: laser · S: squeezer · H: homodyne. Select a component for its orientation.' })]),
        e('section', {}, [e('h4', { text: 'Saved optimizer states z' }), pointsBox,
          e('label', { text: 'View angle ' }, [rotate]), pointDetails,
          e('p', { text: `Horizontal axes: PC1 and PC2 of ${r.projection.dimensions} dimensionless unbounded coordinates; retained variance ${variance[0]}% + ${variance[1]}%. Vertical height: measured loss, common scale across phases. Camera axes rescaled for legibility.` }),
          e('p', { text: 'Circles: first evaluated starts. Squares: final best archive, appearing when first achieved. Colors identify chain slots; hollow means infeasible. Sparse points cannot reveal the intervening path, gradients, basin shape or depth. Nearby projections can hide large distances in discarded coordinates.' })]),
      ]),
      e('p', { className: 'measured-hash', text: `Reconstructed base SHA-256 ${r.base_hash}. Matches the frozen experiment exactly; zero Objective evaluations used for reconstruction.` }),
      e('h4', { text: 'Provenance and downloadable source rows' }),
      e('ul', {}, data.provenance.map(p => e('li', {}, [e('a', { text: p.label, attributes: { href: './' + p.path } }), e('code', { className: 'measured-hash', text: ` SHA-256 ${p.sha256}` })]))),
      e('p', {}, [e('a', { text: 'Projection basis, center, vectors and curve data', attributes: { href: './data/measured.json' } })]),
    );
    draw(); graph();
    live.replaceChildren(e('h3', { text: 'EXP092 · captured experiment progress' }), ...data.live.map(lane => {
      const age = lane.observed_at ? Math.max(0, (Date.now() - Date.parse(lane.observed_at)) / 60000) : null;
      return e('section', {}, [
        e('h4', { text: `Topology ${lane.topology} · ${lane.state.toLowerCase()} at capture` }),
        e('p', { text: age === null ? 'Terminal failure: harness rejected recovered warmup; zero scored evaluations. This is not a rank4 performance result.' : `Observed ${new Date(lane.observed_at).toLocaleString()} · ${Math.floor(age)} minutes ago${age > 35 ? ' · stale snapshot; refresh requires a new local export' : ''}.` }),
        e('ul', {}, lane.methods.map(m => e('li', { text: `${m.method}: ${m.status}${m.evaluations !== undefined ? ` · ${m.evaluations} evaluations · ${(m.seconds / 60).toFixed(1)} scored min` : ''}` }))),
        ...lane.methods.filter(m => m.curve.length).map(m => e('section', {}, [e('h4', { text: `${m.method} captured loss curve` }), measuredCurve({ ...m, resets: [] }, m.seconds)])),
      ]);
    }), e('p', { text: 'Live progress currently records only count and time. Losses become available in terminal method rows; parameter vectors and gradients are not saved. Refresh reads local exported artifacts and never queries the cluster or changes a running experiment.' }));
  }
  async function load() {
    refresh.disabled = true;
    try {
      const response = await fetch('./data/measured.json', { cache: 'no-store' });
      if (!response.ok) throw Error(`HTTP ${response.status}`);
      data = validateMeasured(await response.json()); render();
      status.textContent = `Local export ${new Date(data.exported_at).toLocaleString()}. Snapshot freshness is shown separately for each active lane.`;
    } catch (error) {
      live.replaceChildren(unavailableEvidence(error.message)); replay.replaceChildren(); status.textContent = 'Artifact refresh failed.';
    } finally { refresh.disabled = false; }
  }
  refresh.addEventListener('click', load); load();
}

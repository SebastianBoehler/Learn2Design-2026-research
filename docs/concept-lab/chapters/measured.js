import { element as e, evidenceBadge } from '../components.js';
import { measuredViewer } from '../measured-view.js';

export function renderMeasured(root) {
  const viewer = e('div', { className: 'measured-view' });
  root.replaceChildren(e('article', { className: 'chapter' }, [
    e('h2', { text: 'Watch what the experiment actually saved' }),
    e('p', { className: 'lede', text: 'The instrument graph stays fixed while the optimizer moves through parameter space. A measured loss curve tells us when search improved; saved vectors tell us where individual states lie. Those are different kinds of evidence.' }),
    evidenceBadge('measured', 'hash-verified EXP091 raw and EXP092 local progress'),
    e('p', { text: 'This replay uses real experiment data. Its 3D plot is a projection of sparse recorded states with loss as height. It is not a measured loss surface. The analytic surfaces elsewhere in this article remain teaching models.' }),
    viewer,
    e('h3', { text: 'What would make a trajectory visible?' }),
    e('p', { text: 'A future run must sample the evaluated vector z, measured loss, feasibility, scored timestamp and persistent branch identity together. Branch creation needs a parent and event identifier; a reset needs both its cause and the archive it restores. Physical settings θ require the same bounds and coordinate mapping. Hashes can verify identity but cannot recover vectors.' }),
    e('p', { text: 'Freeze one projection basis for the whole comparison and report discarded variance. Draw discontinuities at resets and replacements. Do not connect an unevaluated proposal to an invented loss, or project gradients that were never recorded. Sampling overhead belongs to the scored clock and must be measured on the intended accelerator before a new instrumented comparison.' }),
    e('h3', { text: 'What this means for the coming week' }),
    e('p', { text: 'The current evidence does not establish a top-ten contender. Submission 48 scored 0.885837, rank 31 of 43 in Round 1. The archive-to-curvature relay lost all three full pairs; adaptive slot replacement lost both tested pairs. Local starts beat wide starts on one diagnostic topology. These results reject specific recipes, not the broader idea of diversity and selective deepening.' }),
    e('p', { text: 'First repair the measurement harness and complete a public-recipe comparison under renewed launch authorization. Then compare the strongest complete reference against at most one justified change on fresh matched topologies. Freeze the candidate September 9 at 18:00 CEST and protect five untouched four-hour candidate/reference pairs (40 GPU-hours). Package for review September 12 at noon; verify the portal deadline before any upload. A100 development results and individual low losses cannot predict the hidden H100 leaderboard.' }),
  ]));
  measuredViewer(viewer);
}

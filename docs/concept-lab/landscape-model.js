export const DOMAIN = 2.45;
export const REPLAY_STEPS = 200;
export const RESET_PROGRESS = 0.58;

const TOPOLOGIES = {
  "topology-a": {
    id: "topology-a",
    label: "Schematic topology A",
    summary: "A broad feasible basin sits opposite a deceptively deep, physically invalid pocket.",
    phase: 0.35,
    tilt: [0.1, -0.06],
    wells: [
      { x: -0.72, y: -0.7, depth: 1.45, width: 0.68 },
      { x: 1.3, y: 0.68, depth: 1.2, width: 0.56 },
      { x: -1.55, y: 0.72, depth: 0.58, width: 0.82 },
    ],
    infeasiblePocket: { x: 1.3, y: 0.68, rx: 0.72, ry: 0.92 },
    initialArchive: [-1.62, 0.82],
    tracks: [
      { role: "control", points: [[-2.2, 1.55], [-1.55, 0.68], [-0.96, -0.32], [-0.72, -0.68]] },
      { role: "independent start", points: [[2.18, 1.82], [1.76, 1.22], [1.34, 0.7]] },
      { role: "independent start", points: [[-2.15, -1.84], [-1.48, -1.34], [-0.9, -0.84], [-0.6, -0.72]] },
      {
        role: "archive reanchor",
        resetAt: 0.58,
        points: [[2.08, -1.82], [1.54, -1.18], [0.82, -0.32]],
        afterReset: [[-0.82, -0.62], [-0.62, -0.76], [-0.54, -0.8]],
      },
      { role: "independent start", points: [[0.2, 2.12], [-0.42, 1.24], [-0.76, 0.18], [-0.72, -0.62]] },
      { role: "independent start", points: [[-0.15, -2.2], [-0.44, -1.42], [-0.66, -0.82]] },
      { role: "independent start", points: [[2.22, 0.08], [1.52, 0.22], [1.3, 0.66]] },
      { role: "independent start", points: [[-2.28, 0.05], [-1.62, 0.34], [-1.08, -0.22], [-0.76, -0.66]] },
    ],
  },
  "topology-b": {
    id: "topology-b",
    label: "Schematic topology B",
    summary: "The feasible low region moves and narrows, so the same starts follow different fates.",
    phase: 1.4,
    tilt: [-0.08, 0.12],
    wells: [
      { x: 1.02, y: -0.88, depth: 1.5, width: 0.6 },
      { x: -1.18, y: 0.58, depth: 1.28, width: 0.54 },
      { x: 0.22, y: 1.35, depth: 0.5, width: 0.76 },
    ],
    infeasiblePocket: { x: -1.18, y: 0.58, rx: 0.78, ry: 0.82 },
    initialArchive: [0.18, 1.42],
    tracks: [
      { role: "control", points: [[-2.2, 1.55], [-0.62, 0.48], [0.62, -0.48], [1.02, -0.86]] },
      { role: "independent start", points: [[2.18, 1.82], [1.66, 0.45], [1.12, -0.72]] },
      { role: "independent start", points: [[-2.15, -1.84], [-1.54, -0.7], [-1.22, 0.5]] },
      {
        role: "archive reanchor",
        resetAt: 0.58,
        points: [[2.08, -1.82], [1.7, -1.42], [1.38, -1.06]],
        afterReset: [[1.08, -0.76], [0.98, -0.9], [0.9, -0.96]],
      },
      { role: "independent start", points: [[0.2, 2.12], [0.35, 1.28], [0.72, 0.08], [1.0, -0.82]] },
      { role: "independent start", points: [[-0.15, -2.2], [0.52, -1.5], [0.96, -0.92]] },
      { role: "independent start", points: [[2.22, 0.08], [1.64, -0.28], [1.08, -0.82]] },
      { role: "independent start", points: [[-2.28, 0.05], [-1.62, 0.38], [-1.2, 0.57]] },
    ],
  },
};

export const topologyIds = Object.freeze(Object.keys(TOPOLOGIES));

export function getTopology(id) {
  const topology = TOPOLOGIES[id];
  if (!topology) throw new Error(`Unknown topology: ${id}`);
  return topology;
}

export function surfaceHeight(id, x, y) {
  const topology = getTopology(id);
  let height = 0.78 + 0.095 * (x * x + y * y)
    + topology.tilt[0] * x + topology.tilt[1] * y
    + 0.11 * Math.sin(1.7 * x + topology.phase) * Math.cos(1.45 * y - topology.phase);
  topology.wells.forEach((well) => {
    const radius = ((x - well.x) ** 2 + (y - well.y) ** 2) / (well.width ** 2);
    height -= well.depth * Math.exp(-radius);
  });
  return height;
}

export function feasibilityMargin(id, x, y) {
  const { infeasiblePocket: pocket } = getTopology(id);
  const outsidePocket = Math.hypot((x - pocket.x) / pocket.rx, (y - pocket.y) / pocket.ry) - 1;
  const insideBox = DOMAIN - Math.max(Math.abs(x), Math.abs(y));
  return Math.min(outsidePocket, insideBox);
}

export function isFeasible(id, x, y) {
  return feasibilityMargin(id, x, y) >= 0;
}

function interpolate(points, progress) {
  const scaled = Math.max(0, Math.min(1, progress)) * (points.length - 1);
  const index = Math.min(Math.floor(scaled), points.length - 2);
  const raw = scaled - index;
  const eased = raw * raw * (3 - 2 * raw);
  return {
    x: points[index][0] + (points[index + 1][0] - points[index][0]) * eased,
    y: points[index][1] + (points[index + 1][1] - points[index][1]) * eased,
  };
}

export function trajectoryPoint(id, trackIndex, progress) {
  const topology = getTopology(id);
  const track = topology.tracks[trackIndex];
  if (!track) throw new Error(`Unknown trajectory: ${trackIndex}`);
  const reset = track.resetAt !== undefined && progress >= track.resetAt;
  const localProgress = reset
    ? (progress - track.resetAt) / (1 - track.resetAt)
    : progress / (track.resetAt ?? 1);
  const points = reset
    ? [[reanchorPoint(id).x, reanchorPoint(id).y], ...track.afterReset.slice(1)]
    : track.points;
  const point = interpolate(points, localProgress);
  return {
    ...point,
    loss: surfaceHeight(id, point.x, point.y),
    feasible: isFeasible(id, point.x, point.y),
    reset,
    role: track.role,
  };
}

const reanchors = new Map();
const archives = new Map();

function initialArchive(id) {
  const topology = getTopology(id);
  const [initialX, initialY] = topology.initialArchive;
  return { x: initialX, y: initialY, loss: surfaceHeight(id, initialX, initialY), track: -1 };
}

function updateArchive(id, progress, archive) {
  let best = archive;
  getTopology(id).tracks.forEach((_, trackIndex) => {
    const point = trajectoryPoint(id, trackIndex, progress);
    if (point.feasible && point.loss < best.loss) best = { ...point, track: trackIndex };
  });
  return best;
}

function reanchorPoint(id) {
  if (!reanchors.has(id)) {
    let best = initialArchive(id);
    // Only completed evaluations before the jump may supply its destination.
    for (let step = 0; step < RESET_PROGRESS * REPLAY_STEPS; step += 1) {
      best = updateArchive(id, step / REPLAY_STEPS, best);
    }
    reanchors.set(id, best);
  }
  return reanchors.get(id);
}

export function replayStep(progress) {
  return Math.floor(Math.max(0, Math.min(1, progress)) * REPLAY_STEPS + 1e-9);
}

export function archiveAtProgress(id, progress) {
  if (!archives.has(id)) {
    let best = initialArchive(id);
    const frames = [];
    for (let step = 0; step <= REPLAY_STEPS; step += 1) {
      best = updateArchive(id, step / REPLAY_STEPS, best);
      frames.push(Object.freeze({ ...best }));
    }
    archives.set(id, frames);
  }
  // Fixed evaluation times preserve history when scrubbing or resizing.
  return archives.get(id)[replayStep(progress)];
}

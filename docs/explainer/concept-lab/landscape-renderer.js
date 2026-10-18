import { DOMAIN, RESET_PROGRESS, REPLAY_STEPS, getTopology, isFeasible,
  surfaceHeight, trajectoryPoint, archiveAtProgress, replayStep } from "./landscape-model.js";

const GRID_SIZE = 25;
const AMBER = "#ffcc80";
const TEAL = "#79d8cf";

export function projectPoint(point, width, height, yaw, map = false, pitch = 0.49) {
  if (map) {
    const scale = Math.min(width - 96, height - 88) / (2 * DOMAIN);
    return { x: width / 2 + point.x * scale, y: height / 2 - point.y * scale, depth: 0 };
  }
  const scale = Math.min((width - 64) / 7.1, (height - 80) / 5.6);
  const rotatedX = point.x * Math.cos(yaw) - point.y * Math.sin(yaw);
  const depth = point.x * Math.sin(yaw) + point.y * Math.cos(yaw);
  return { x: width / 2 + rotatedX * scale,
    y: height * 0.57 + depth * scale * Math.sin(pitch) * 0.91 - point.z * scale * Math.cos(pitch) * 0.91, depth };
}

function surfaceColor(loss) {
  const t = Math.max(0, Math.min(1, (loss + 0.9) / 3.4));
  return `hsl(173 ${44 - t * 24}% ${62 - t * 46}%)`;
}

export function buildSurfaceMesh(topologyId, width, height, yaw) {
  const vertices = [];
  for (let row = 0; row <= GRID_SIZE; row += 1) {
    const line = [];
    for (let column = 0; column <= GRID_SIZE; column += 1) {
      const x = -DOMAIN + (column / GRID_SIZE) * DOMAIN * 2;
      const y = -DOMAIN + (row / GRID_SIZE) * DOMAIN * 2;
      const z = surfaceHeight(topologyId, x, y);
      line.push({ ...projectPoint({ x, y, z }, width, height, yaw), worldX: x, worldY: y, z });
    }
    vertices.push(line);
  }
  const cells = [];
  for (let row = 0; row < GRID_SIZE; row += 1) {
    for (let column = 0; column < GRID_SIZE; column += 1) {
      const points = [
        vertices[row][column], vertices[row][column + 1],
        vertices[row + 1][column + 1], vertices[row + 1][column],
      ];
      const x = points.reduce((sum, point) => sum + point.worldX, 0) / 4;
      const y = points.reduce((sum, point) => sum + point.worldY, 0) / 4;
      cells.push({
        points,
        depth: points.reduce((sum, point) => sum + point.depth, 0) / 4,
        loss: points.reduce((sum, point) => sum + point.z, 0) / 4,
        feasible: isFeasible(topologyId, x, y),
      });
    }
  }
  return cells.sort((a, b) => a.depth - b.depth);
}

function polygon(context, points) {
  context.beginPath();
  points.forEach((point, index) => index
    ? context.lineTo(point.x, point.y) : context.moveTo(point.x, point.y));
  context.closePath();
}

function line(context, points, color, width = 1, dash = []) {
  context.beginPath();
  points.forEach((point, index) => index
    ? context.lineTo(point.x, point.y) : context.moveTo(point.x, point.y));
  context.strokeStyle = color;
  context.lineWidth = width;
  context.setLineDash(dash);
  context.stroke();
  context.setLineDash([]);
}

function label(context, text, point, align = "left", color = "#c9d8d3") {
  context.font = "12px Helvetica, Arial, sans-serif";
  context.textAlign = align;
  context.fillStyle = color;
  context.fillText(text, point.x, point.y);
}

function contours(context, corners) {
  // Triangulation avoids ambiguous saddle cases in a four-corner contour cell.
  for (const indices of [[0, 1, 2], [0, 2, 3]]) {
    const triangle = indices.map((index) => corners[index]);
    for (const level of [-0.5, 0, 0.5, 1, 1.5, 2]) {
      const cuts = [];
      triangle.forEach((a, index) => {
        const b = triangle[(index + 1) % 3];
        if ((a.z < level) === (b.z < level)) return;
        const t = (level - a.z) / (b.z - a.z);
        cuts.push({ x: a.x + (b.x - a.x) * t, y: a.y + (b.y - a.y) * t });
      });
      if (cuts.length === 2) line(context, cuts, "#d5e8df66", 0.8);
    }
  }
}

function terrain(context, topologyId, width, height, yaw, map, project) {
  buildSurfaceMesh(topologyId, width, height, yaw).forEach((cell) => {
    const points = cell.points.map((p) => ({ ...project({ x: p.worldX, y: p.worldY, z: p.z }), z: p.z }));
    polygon(context, points);
    context.fillStyle = surfaceColor(cell.loss);
    context.fill();
    if (map) contours(context, points);
    else {
      context.strokeStyle = "#d5e8df18";
      context.lineWidth = 0.6;
      context.stroke();
    }
  });
  const pocket = getTopology(topologyId).infeasiblePocket;
  const boundary = Array.from({ length: 101 }, (_, i) => {
    const angle = i * Math.PI / 50;
    const x = pocket.x + pocket.rx * Math.cos(angle);
    const y = pocket.y + pocket.ry * Math.sin(angle);
    return project({ x, y, z: surfaceHeight(topologyId, x, y) + 0.015 });
  });
  polygon(context, boundary);
  context.fillStyle = "#ef897b38";
  context.fill();
  // Hatching encodes infeasibility independently from the loss color scale.
  context.save();
  context.clip();
  for (let x = -height; x < width; x += 12) {
    line(context, [{ x, y: height }, { x: x + height, y: 0 }], "#ffad9988");
  }
  context.restore();
  line(context, boundary, "#ffad99", 1.5, [5, 4]);
}

function axes(context, project, width, height, map) {
  if (map) {
    const a = project({ x: -DOMAIN, y: -DOMAIN, z: 0 });
    const b = project({ x: DOMAIN, y: DOMAIN, z: 0 });
    label(context, "u →", { x: width / 2, y: a.y + 32 }, "center");
    label(context, "v ↑", { x: a.x - 10, y: height / 2 }, "right");
    label(context, "−2.45", { x: a.x, y: a.y + 17 }, "center");
    label(context, "+2.45", { x: b.x, y: a.y + 17 }, "center");
    label(context, "+2.45", { x: a.x - 6, y: b.y + 4 }, "right");
    return;
  }
  const origin = project({ x: -DOMAIN, y: DOMAIN, z: -1 });
  const u = project({ x: DOMAIN, y: DOMAIN, z: -1 });
  const v = project({ x: -DOMAIN, y: -DOMAIN, z: -1 });
  line(context, [v, origin, u], "#a6b9b0", 1);
  label(context, "u →", { x: u.x + 3, y: u.y + 18 }, "center");
  label(context, "v →", { x: v.x, y: v.y + 18 }, "center");
  line(context, [{ x: 22, y: 120 }, { x: 22, y: 56 }], "#a6b9b0", 1);
  label(context, "↑ loss", { x: 15, y: 44 });
  label(context, "lower", { x: 15, y: 137 });
  label(context, "is better", { x: 15, y: 152 });
}

function tracks(context, topologyId, progress, project) {
  getTopology(topologyId).tracks.forEach((track, index) => {
    const color = index === 0 ? AMBER : TEAL;
    const end = replayStep(progress);
    let previous;
    for (let step = 0; step <= end; step += 1) {
      const point = trajectoryPoint(topologyId, index, step / REPLAY_STEPS);
      const p = project({ ...point, z: point.loss + 0.04 });
      const jump = track.resetAt && step === Math.round(RESET_PROGRESS * REPLAY_STEPS);
      if (previous) line(context, [previous, p], jump ? AMBER : color,
        index === 0 || jump ? 2.2 : 1.3, jump ? [5, 5] : []);
      previous = p;
    }
    const current = trajectoryPoint(topologyId, index, end / REPLAY_STEPS);
    context.beginPath();
    context.arc(previous.x, previous.y, index === 0 ? 5 : 3.5, 0, Math.PI * 2);
    context.fillStyle = current.feasible ? color : "#0c1917";
    context.fill();
    context.strokeStyle = current.feasible ? "#0c1917" : "#ffad99";
    context.lineWidth = 1.5;
    context.stroke();
  });
}

export function drawTerrainScene(context, { topologyId, width, height, yaw, map = false, pitch = 0.49 }) {
  const project = (point) => projectPoint(point, width, height, yaw, map, pitch);
  context.fillStyle = "#101b19";
  context.fillRect(0, 0, width, height);
  terrain(context, topologyId, width, height, yaw, map, project);
  axes(context, project, width, height, map);
  return project;
}

export function drawLandscape(context, options) {
  const { topologyId, progress } = options;
  const project = drawTerrainScene(context, options);
  tracks(context, topologyId, progress, project);
  const archive = archiveAtProgress(topologyId, progress);
  const point = project({ ...archive, z: archive.loss + 0.08 });
  polygon(context, [{ x: point.x, y: point.y - 8 }, { x: point.x + 8, y: point.y },
    { x: point.x, y: point.y + 8 }, { x: point.x - 8, y: point.y }]);
  context.fillStyle = "#fff2c7";
  context.fill();
  context.strokeStyle = "#101b19";
  context.lineWidth = 2;
  context.stroke();
  return archive;
}

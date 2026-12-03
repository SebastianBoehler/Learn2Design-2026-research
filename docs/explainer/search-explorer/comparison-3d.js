function sampledEnvelope(points, project) {
  const size = 16;
  const cells = Array.from({length: size}, () => Array(size).fill(null));
  const bin = (value) => Math.max(0, Math.min(size - 1, Math.floor((value + 1) * size / 2)));
  const center = (index) => (index + 0.5) * 2 / size - 1;
  for (const point of points) {
    if (point.row.kind !== "sample" || !point.row.feasible) continue;
    const x = bin(point.x);
    const y = bin(point.y);
    const cell = cells[x][y] ??= {count: 0, z: Infinity};
    cell.count += 1;
    cell.z = Math.min(cell.z, point.z);
  }
  const vertices = cells.map((column, x) => column.map((cell, y) => cell?.count >= 3
    ? {z: cell.z, pixel: project(center(x), center(y), cell.z)} : null));
  const triangles = [];
  for (let x = 1; x < size; x++) {
    for (let y = 1; y < size; y++) {
      const [a, b, c, d] = [vertices[x-1][y-1], vertices[x][y-1], vertices[x-1][y], vertices[x][y]];
      if (a && b && c) triangles.push([a, b, c]);
      if (b && c && d) triangles.push([b, c, d]);
    }
  }
  return triangles;
}

function lossLandscape(canvas, rows, visible, camera, selected, pins, color, surface) {
  const withPosition = rows.filter(r => r.physics && r.kind !== "commit");
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const ratio = window.devicePixelRatio || 1;
  canvas.width = width * ratio;
  canvas.height = height * ratio;
  const ctx = canvas.getContext("2d");
  ctx.scale(ratio, ratio);

  const xDomain = extent(withPosition.map(r => r.physics[0]));
  const yDomain = extent(withPosition.map(r => r.physics[1]));
  const lossDomain = extent(withPosition.map(r => Math.asinh(r.loss)));
  const unit = (value, range) => (value - range[0]) / (range[1] - range[0]);
  const project = projector(width, height, camera, false);
  const points = visible.filter(r => r.physics && r.kind !== "commit").map(row => {
    const x = 2 * unit(row.physics[0], xDomain) - 1;
    const y = 2 * unit(row.physics[1], yDomain) - 1;
    const z = unit(Math.asinh(row.loss), lossDomain);
    return {row, x, y, z, pixel: project(x, y, z)};
  });
  const ink = getComputedStyle(canvas).color;
  function segment(a, b) {
    ctx.beginPath();
    ctx.moveTo(a[0], a[1]);
    ctx.lineTo(b[0], b[1]);
    ctx.stroke();
  }
  ctx.strokeStyle = ink;
  ctx.globalAlpha = 0.18;
  for (let i = -1; i <= 1; i += 0.25) {
    segment(project(i, -1, 0), project(i, 1, 0));
    segment(project(-1, i, 0), project(1, i, 0));
  }
  segment(project(-1, -1, 0), project(-1, -1, 1));
  ctx.globalAlpha = 1;

  const faces = surface ? sampledEnvelope(points, project) : [];
  const depth = (face) => face.reduce((sum, p) => sum + p.pixel[2], 0);
  faces.sort((a, b) => depth(a) - depth(b));
  for (const [a, b, c] of faces) {
    const z = (a.z + b.z + c.z) / 3;
    ctx.fillStyle = `hsla(${174 - z * 120}, 58%, 48%, .28)`;
    ctx.strokeStyle = `hsla(${174 - z * 120}, 58%, 48%, .44)`;
    ctx.beginPath();
    ctx.moveTo(a.pixel[0], a.pixel[1]);
    ctx.lineTo(b.pixel[0], b.pixel[1]);
    ctx.lineTo(c.pixel[0], c.pixel[1]);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
  }

  const hits = [];
  points.sort((a, b) => (a.row.kind !== "sample") - (b.row.kind !== "sample") || a.pixel[2] - b.pixel[2]);
  for (const {row, pixel: [x, y]} of points) {
    const focus = row === selected || pins.has(row);
    ctx.strokeStyle = color(row);
    ctx.fillStyle = color(row);
    ctx.beginPath();
    ctx.globalAlpha = row.kind === "sample" && !focus ? 0.24 : 1;
    ctx.arc(x, y, focus ? 5.5 : row.kind === "sample" ? 1.4 : 3.2, 0, Math.PI * 2);
    if (row.kind === "traj" || row.feasible === false) ctx.stroke();
    else ctx.fill();
    if (focus) {
      ctx.strokeStyle = ink;
      ctx.beginPath();
      ctx.arc(x, y, 7.5, 0, Math.PI * 2);
      ctx.stroke();
    }
    hits.push({row, x, y});
  }

  ctx.globalAlpha = 1;
  ctx.fillStyle = ink;
  ctx.font = "11px system-ui";
  for (const z of [0, 0.25, 0.5, 0.75, 1]) {
    const [x, y] = project(-1, -1, z);
    ctx.fillText(Math.sinh(lossDomain[0] + z * (lossDomain[1] - lossDomain[0])).toPrecision(3), x - 46, y + 4);
  }
  for (const [a, b, label] of [[1, -1, "Physics PC1"], [-1, 1, "Physics PC2"]]) {
    const [x, y] = project(a, b, 0);
    ctx.fillText(label, x + 3, y + 11);
  }
  ctx.fillText("Height: recorded loss (asinh scale) ↓", 8, 15);
  return {hits, faces: faces.length};
}

const canvas = document.querySelector("#scene");
const ctx = canvas.getContext("2d");

const inputs = {
  width: document.querySelector("#width"),
  height: document.querySelector("#height"),
  depth: document.querySelector("#depth"),
  ratio: document.querySelector("#ratio"),
  ratioValue: document.querySelector("#ratioValue"),
  seed: document.querySelector("#seed"),
  algorithm: document.querySelector("#algorithm"),
  diagonal: document.querySelector("#diagonal"),
};

const buttons = {
  generate: document.querySelector("#generateBtn"),
  solve: document.querySelector("#solveBtn"),
};

const metrics = {
  status: document.querySelector("#status"),
  distance: document.querySelector("#distance"),
  visited: document.querySelector("#visited"),
  runtime: document.querySelector("#runtime"),
};

let state = {
  world: null,
  start: [0, 0, 0],
  goal: [27, 17, 9],
  result: null,
  cell: 18,
  originX: 0,
  originY: 0,
};

function worldConfig() {
  const width = Number(inputs.width.value);
  const height = Number(inputs.height.value);
  const depth = Number(inputs.depth.value);
  return {
    width,
    height,
    depth,
    obstacle_ratio: Number(inputs.ratio.value),
    seed: Number(inputs.seed.value),
    start: [0, 0, 0],
    goal: [width - 1, height - 1, depth - 1],
  };
}

async function postJson(path, payload) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  const data = await response.json();
  if (!response.ok) {
    throw new Error(data.error || "Request failed");
  }
  return data;
}

async function generateWorld() {
  setBusy(true, "Generating");
  try {
    const payload = await postJson("/api/generate", worldConfig());
    state.world = payload.world;
    state.start = payload.start;
    state.goal = payload.goal;
    state.result = null;
    updateMetrics(null);
    draw();
  } catch (error) {
    showError(error);
  } finally {
    setBusy(false);
  }
}

async function solveWorld() {
  if (!state.world) {
    await generateWorld();
  }
  setBusy(true, "Solving");
  try {
    const payload = await postJson("/api/solve", {
      world: state.world,
      start: state.start,
      goal: state.goal,
      algorithm: inputs.algorithm.value,
      diagonal: inputs.diagonal.checked,
      seed: Number(inputs.seed.value),
    });
    state.world = payload.world;
    state.start = payload.start;
    state.goal = payload.goal;
    state.result = payload.result;
    updateMetrics(payload.result);
    draw();
  } catch (error) {
    showError(error);
  } finally {
    setBusy(false);
  }
}

function setBusy(isBusy, label = "") {
  buttons.generate.disabled = isBusy;
  buttons.solve.disabled = isBusy;
  if (isBusy) {
    metrics.status.textContent = label;
  }
}

function showError(error) {
  metrics.status.textContent = error.message;
}

function updateMetrics(result) {
  if (!result) {
    metrics.status.textContent = "Ready";
    metrics.distance.textContent = "-";
    metrics.visited.textContent = "-";
    metrics.runtime.textContent = "-";
    return;
  }
  metrics.status.textContent = result.found ? "Path found" : "No path";
  metrics.distance.textContent = result.found ? result.distance.toFixed(2) : "-";
  metrics.visited.textContent = String(result.visited_nodes);
  metrics.runtime.textContent = `${result.elapsed_ms.toFixed(2)} ms`;
}

function resizeCanvas() {
  const rect = canvas.parentElement.getBoundingClientRect();
  const ratio = window.devicePixelRatio || 1;
  canvas.width = Math.floor(rect.width * ratio);
  canvas.height = Math.floor(rect.height * ratio);
  ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
  draw();
}

function configureProjection() {
  if (!state.world) return;
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  const spanX = state.world.width + state.world.height;
  const spanY = (state.world.width + state.world.height) * 0.5 + state.world.depth * 0.9;
  state.cell = Math.max(6, Math.min((width - 80) / spanX, (height - 80) / spanY));
  state.originX = width / 2;
  state.originY = 56 + state.world.depth * state.cell * 0.85;
}

function project(point) {
  const [x, y, z] = point;
  return {
    x: state.originX + (x - y) * state.cell,
    y: state.originY + (x + y) * state.cell * 0.5 - z * state.cell * 0.85,
  };
}

function draw() {
  const width = canvas.clientWidth;
  const height = canvas.clientHeight;
  ctx.clearRect(0, 0, width, height);
  drawBackground(width, height);
  if (!state.world) return;
  configureProjection();
  drawGround();
  drawObstacles();
  drawPath();
  drawEndpoint(state.start, "#1f9d55");
  drawEndpoint(state.goal, "#d99a00");
}

function drawBackground(width, height) {
  ctx.fillStyle = "#ffffff";
  ctx.fillRect(0, 0, width, height);
  ctx.fillStyle = "#f6f8fb";
  for (let y = 0; y < height; y += 28) {
    ctx.fillRect(0, y, width, 1);
  }
}

function drawGround() {
  const { width, height } = state.world;
  ctx.strokeStyle = "#d6dde7";
  ctx.lineWidth = 1;

  for (let x = 0; x <= width; x += Math.max(1, Math.floor(width / 8))) {
    const a = project([x, 0, 0]);
    const b = project([x, height, 0]);
    line(a, b);
  }
  for (let y = 0; y <= height; y += Math.max(1, Math.floor(height / 8))) {
    const a = project([0, y, 0]);
    const b = project([width, y, 0]);
    line(a, b);
  }
}

function drawObstacles() {
  const obstacles = [...state.world.obstacles].sort((a, b) => a[0] + a[1] + a[2] - (b[0] + b[1] + b[2]));
  for (const cell of obstacles) {
    drawCube(cell, {
      top: "#7e8da1",
      left: "#536274",
      right: "#65758a",
      stroke: "rgba(27, 36, 48, 0.18)",
    });
  }
}

function drawPath() {
  const path = state.result?.path || [];
  if (path.length < 2) return;
  ctx.strokeStyle = "#e23d28";
  ctx.lineWidth = Math.max(3, state.cell * 0.22);
  ctx.lineJoin = "round";
  ctx.lineCap = "round";
  ctx.beginPath();
  path.forEach((point, index) => {
    const projected = projectCenter(point);
    if (index === 0) {
      ctx.moveTo(projected.x, projected.y);
    } else {
      ctx.lineTo(projected.x, projected.y);
    }
  });
  ctx.stroke();
}

function drawEndpoint(cell, color) {
  drawCube(cell, {
    top: tint(color, 1.18),
    left: tint(color, 0.78),
    right: color,
    stroke: "rgba(27, 36, 48, 0.28)",
  });
}

function drawCube(cell, colors) {
  const c = state.cell;
  const top = project([cell[0], cell[1], cell[2] + 1]);
  const p1 = { x: top.x, y: top.y - c * 0.45 };
  const p2 = { x: top.x + c, y: top.y };
  const p3 = { x: top.x, y: top.y + c * 0.45 };
  const p4 = { x: top.x - c, y: top.y };
  const bottom = { x: top.x, y: top.y + c * 1.25 };

  polygon([p4, p3, bottom, { x: top.x - c, y: top.y + c * 0.8 }], colors.left, colors.stroke);
  polygon([p3, p2, { x: top.x + c, y: top.y + c * 0.8 }, bottom], colors.right, colors.stroke);
  polygon([p1, p2, p3, p4], colors.top, colors.stroke);
}

function polygon(points, fill, stroke) {
  ctx.beginPath();
  points.forEach((point, index) => {
    if (index === 0) ctx.moveTo(point.x, point.y);
    else ctx.lineTo(point.x, point.y);
  });
  ctx.closePath();
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.strokeStyle = stroke;
  ctx.lineWidth = 1;
  ctx.stroke();
}

function line(a, b) {
  ctx.beginPath();
  ctx.moveTo(a.x, a.y);
  ctx.lineTo(b.x, b.y);
  ctx.stroke();
}

function projectCenter(point) {
  const projected = project([point[0] + 0.5, point[1] + 0.5, point[2] + 1.25]);
  return projected;
}

function tint(hex, factor) {
  const value = hex.replace("#", "");
  const r = Math.min(255, Math.round(parseInt(value.slice(0, 2), 16) * factor));
  const g = Math.min(255, Math.round(parseInt(value.slice(2, 4), 16) * factor));
  const b = Math.min(255, Math.round(parseInt(value.slice(4, 6), 16) * factor));
  return `rgb(${r}, ${g}, ${b})`;
}

inputs.ratio.addEventListener("input", () => {
  inputs.ratioValue.textContent = Number(inputs.ratio.value).toFixed(2);
});
buttons.generate.addEventListener("click", generateWorld);
buttons.solve.addEventListener("click", solveWorld);
window.addEventListener("resize", resizeCanvas);

resizeCanvas();
generateWorld();


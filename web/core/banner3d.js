// Port of injector/vcinject/banner3d.py: the game on mGBA's handheld, over a name plate.
import { Cgfx } from './cgfx.js';

export const ATLAS = 256, SCREEN_H = 190, PLATE_Y = 190, PLATE_H = 58;
const LIMIT = 0x80000;                        // What the HOME Menu accepts once decompressed
const SCREEN = [-5.62, 5.66, -3.68, 4.70];    // x and y of the model's screen
const VIEW = [-13, 13, -7.5, 5.5];            // What a full banner image covers
const uv = (x, y) => [x / ATLAS, 1 - y / ATLAS];
const rad = degrees => degrees * Math.PI / 180;

// A rounded plate with thickness: front face plus its side.
function plate() {
  const halfW = 8.6, halfH = 1.95, radius = 0.75, depth = 0.9, cy = -5.45, outline = [];
  for (const [sx, sy, start] of [[1, 1, 0], [-1, 1, 90], [-1, -1, 180], [1, -1, 270]]) {
    for (let step = 0; step < 5; step++) {
      const a = rad(start + step * 22.5);
      outline.push([sx * (halfW - radius) + radius * Math.cos(a), sy * (halfH - radius) + radius * Math.sin(a)]);
    }
  }
  const n = outline.length, indices = [];
  const vertices = [[0, cy, depth, ...uv(128, PLATE_Y + PLATE_H / 2)]];
  for (const [x, y] of outline) {
    vertices.push([x, cy + y, depth, ...uv(128 + x / halfW * 127, PLATE_Y + PLATE_H / 2 - y / halfH * (PLATE_H / 2 - 1))]);
  }
  for (let i = 0; i < n; i++) indices.push(0, 1 + i, 1 + (i + 1) % n);
  const side = vertices.length;
  for (const [x, y] of outline) vertices.push([x, cy + y, depth, ...uv(128, 253)], [x, cy + y, 0, ...uv(128, 253)]);
  for (let i = 0; i < n; i++) {
    const a = side + 2 * i, b = side + 2 * ((i + 1) % n);
    indices.push(a, a + 1, b, b, a + 1, b + 1);
  }
  return { vertices, indices };
}

// Makes the handheld smaller, tilts it and moves it above the plate.
function put(vertices) {
  const scale = 0.60, ay = rad(-20), ax = rad(10);
  return vertices.map(([x, y, z, u, v]) => {
    [x, z] = [x * Math.cos(ay) + z * Math.sin(ay), z * Math.cos(ay) - x * Math.sin(ay)];
    [y, z] = [y * Math.cos(ax) - z * Math.sin(ax), y * Math.sin(ax) + z * Math.cos(ax)];
    return [x * scale, y * scale + 1.35, z * scale + 1.2, u, v];
  });
}

// atlas: 256x256 RGB, the screen's picture over the plate's face
export function makeModel(base, atlas) {
  const model = new Cgfx(base), { A, B } = model.textures;
  // A and B share one mesh, which frees the other for the screen and the plate
  const joined = new Uint8Array(A.w * A.h * 6);
  for (let y = 0; y < A.h; y++) {
    joined.set(B.rgb.subarray(y * A.w * 3, (y + 1) * A.w * 3), y * A.w * 6);
    joined.set(A.rgb.subarray(y * A.w * 3, (y + 1) * A.w * 3), y * A.w * 6 + A.w * 3);
  }
  model.textures.B = { w: A.w * 2, h: A.h, rgb: joined };
  const a = model.shapes.A, b = model.shapes.B;
  model.shapes.B = {
    vertices: [...b.vertices.map(([x, y, z, u, v]) => [x, y, z, u / 2, v]),
      ...a.vertices.map(([x, y, z, u, v]) => [x, y, z, u / 2 + .5, v])],
    indices: [...b.indices, ...a.indices.map(i => i + b.vertices.length)],
  };
  const [left, right, bottom, top] = SCREEN;
  // Just above the screen's own surface
  let z = -Infinity;
  for (const v of model.shapes.COMMON.vertices) {
    if (left - 1 < v[0] && v[0] < right + 1 && bottom - 1 < v[1] && v[1] < top + 1) z = Math.max(z, v[2]);
  }
  z += 0.04;
  const screen = [[left, bottom, z, ...uv(.5, SCREEN_H - .5)], [right, bottom, z, ...uv(255.5, SCREEN_H - .5)],
    [right, top, z, ...uv(255.5, .5)], [left, top, z, ...uv(.5, .5)]];
  for (const shape of Object.values(model.shapes)) shape.vertices = put(shape.vertices);
  const { vertices, indices } = plate();
  model.shapes.A = { vertices: [...put(screen), ...vertices], indices: [0, 1, 2, 0, 2, 3, ...indices.map(i => i + 4)] };
  model.textures.A = { w: ATLAS, h: ATLAS, rgb: atlas };
  return model;
}

export function saveModel(model) {
  const data = model.save();
  if (data.length > LIMIT) throw new Error('The 3D banner is too large for the HOME Menu');
  return data;
}

// What the banner looks like from the front, as RGBA.
export function renderModel(model, width = 512, height = 256) {
  const [left, right, bottom, top] = VIEW, sx = width / (right - left), sy = height / (top - bottom);
  const out = new Uint8ClampedArray(width * height * 4), depth = new Float32Array(width * height).fill(-1e9);
  for (const [name, { vertices, indices }] of Object.entries(model.shapes)) {
    const { w, h, rgb } = model.textures[name];
    const points = vertices.map(([x, y, z]) => [(x - left) * sx, (top - y) * sy, z]);
    for (let t = 0; t + 2 < indices.length; t += 3) {
      const [a, b, c] = [indices[t], indices[t + 1], indices[t + 2]];
      const [x0, y0, z0] = points[a], [x1, y1, z1] = points[b], [x2, y2, z2] = points[c];
      const area = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0);
      if (area >= -1e-9) continue;  // Facing away
      const [,,, u0, v0] = vertices[a], [,,, u1, v1] = vertices[b], [,,, u2, v2] = vertices[c];
      const endY = Math.min(height, Math.floor(Math.max(y0, y1, y2)) + 2), endX = Math.min(width, Math.floor(Math.max(x0, x1, x2)) + 2);
      for (let y = Math.max(0, Math.floor(Math.min(y0, y1, y2))); y < endY; y++) {
        for (let x = Math.max(0, Math.floor(Math.min(x0, x1, x2))); x < endX; x++) {
          const w1 = ((x - x0) * (y2 - y0) - (x2 - x0) * (y - y0)) / area;
          const w2 = ((x1 - x0) * (y - y0) - (x - x0) * (y1 - y0)) / area, w0 = 1 - w1 - w2;
          if (w0 < -1e-6 || w1 < -1e-6 || w2 < -1e-6) continue;
          const z = w0 * z0 + w1 * z1 + w2 * z2, at = y * width + x;
          if (z <= depth[at]) continue;
          depth[at] = z;
          const tx = Math.min(w - 1, Math.max(0, Math.floor((w0 * u0 + w1 * u1 + w2 * u2) * w)));
          const ty = Math.min(h - 1, Math.max(0, Math.floor((1 - (w0 * v0 + w1 * v1 + w2 * v2)) * h)));
          const i = (ty * w + tx) * 3;
          out[at * 4] = rgb[i]; out[at * 4 + 1] = rgb[i + 1]; out[at * 4 + 2] = rgb[i + 2]; out[at * 4 + 3] = 255;
        }
      }
    }
  }
  return { width, height, data: out };
}

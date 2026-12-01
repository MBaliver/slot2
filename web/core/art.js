// Port of injector/vcinject/art.py: the HOME Menu icon (48x48) and banner (256x128) on a canvas.
import { ATLAS, PLATE_H, PLATE_Y, SCREEN_H } from './banner3d.js';

const SPINE = 0.19;  // Width of the "GAME BOY ADVANCE" strip on the left of every box
const font = (weight, size, style = '') => `${style} ${weight} ${size}px Inter, system-ui, sans-serif`;
const smooth = ctx => { ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high'; return ctx; };
const canvas = (w, h) => smooth(Object.assign(document.createElement('canvas'), { width: w, height: h }).getContext('2d', { willReadFrequently: true }));
const gradient = (ctx, y0, y1, from, to) => {
  const fill = ctx.createLinearGradient(0, y0, 0, y1);
  fill.addColorStop(0, from);
  fill.addColorStop(1, to);
  return fill;
};
const rect = (ctx, x, y, w, h, fill, radius = 0) => {
  ctx.fillStyle = fill;
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, radius);
  ctx.fill();
};
const write = (ctx, text, x, y, style, fill) => {
  ctx.font = style;
  ctx.fillStyle = fill;
  ctx.textAlign = 'center';
  ctx.fillText(text, x, y);
};

export const loadFonts = () => Promise.all(['400', '500', '700'].map(weight => document.fonts.load(font(weight, 16), 'Aã')));

export async function toBitmap(blob) {
  if (blob.size > 20 * 1024 * 1024) throw new Error('The image is larger than 20 MB');
  try {
    const bitmap = await createImageBitmap(blob);
    if (Math.max(bitmap.width, bitmap.height) <= 1024) return bitmap;
    const scale = 1024 / Math.max(bitmap.width, bitmap.height);
    return scaled(bitmap, 0, 0, bitmap.width, bitmap.height,
      Math.max(1, Math.round(bitmap.width * scale)), Math.max(1, Math.round(bitmap.height * scale)));
  } catch { throw new Error('This image could not be read'); }
}

// Browsers blur or alias when shrinking a lot at once, so it goes by halves.
function scaled(source, x, y, w, h, outW, outH) {
  while (w >= outW * 2 && h >= outH * 2) {
    const nw = Math.max(outW, Math.round(w / 2)), nh = Math.max(outH, Math.round(h / 2)), half = canvas(nw, nh);
    half.drawImage(source, x, y, w, h, 0, 0, nw, nh);
    [source, x, y, w, h] = [half.canvas, 0, 0, nw, nh];
  }
  const out = canvas(outW, outH);
  out.drawImage(source, x, y, w, h, 0, 0, outW, outH);
  return out.canvas;
}

function cover({ bitmap, kind }, outW, outH, zoom, fx, fy, spine) {
  const { width: w, height: h } = bitmap;
  const left = kind === 'boxart' && !spine && w / h > 0.9 && w / h < 1.15 ? Math.floor(w * SPINE) : 0;
  const area = w - left, scale = Math.min(area / outW, h / outH) / Math.max(1, Math.min(4, zoom));
  const cw = Math.max(1, Math.floor(outW * scale)), ch = Math.max(1, Math.floor(outH * scale));
  return scaled(bitmap, left + Math.floor((area - cw) * fx), Math.floor((h - ch) * fy), cw, ch, outW, outH);
}

function contain({ bitmap }, maxW, maxH) {
  const { width: w, height: h } = bitmap, scale = Math.min(maxW / w, maxH / h);
  return scaled(bitmap, 0, 0, w, h, Math.max(1, Math.round(w * scale)), Math.max(1, Math.round(h * scale)));
}

export function wrap(text, width, lines) {
  const cut = text.indexOf(' - ');
  if (cut >= 0) {
    // Series and subtitle read better on separate lines
    const head = wrap(text.slice(0, cut), width, lines);
    return head.length < lines ? [...head, ...wrap(text.slice(cut + 3), width, lines - head.length)] : head;
  }
  let out = [];
  for (const word of text.split(/\s+/).filter(Boolean)) {
    if (out.length && out.at(-1).length + 1 + word.length <= width) out[out.length - 1] += ' ' + word;
    else out.push(word);
  }
  if (out.length > lines) {
    out = out.slice(0, lines);
    out[lines - 1] = out[lines - 1].slice(0, width - 1).replace(/[ \-:]+$/, '') + '…';
  }
  return out;
}

const initials = title => title.split(/[\s\-:]+/).filter(word => /^[\p{L}\p{N}]/u.test(word)).slice(0, 3)
  .map(word => [...word][0]).join('').toUpperCase() || 'GBA';

// Stands in for artwork: the game's initials on a screen.
export function placeholder(title) {
  const ctx = canvas(240, 240);
  rect(ctx, 0, 0, 240, 240, gradient(ctx, 0, 240, '#5d6791', '#343b60'));
  write(ctx, initials(title), 120, 148, font(700, 84), '#fff');
  return { bitmap: ctx.canvas, kind: 'upload' };
}

export function icon(picture, { zoom, focusX, focusY, spine }) {
  const ctx = canvas(48, 48);
  rect(ctx, 0, 0, 48, 48, gradient(ctx, 0, 48, '#fff', '#b4bac4'));
  rect(ctx, 1.5, 1.5, 45, 45, '#4b5361');
  if (picture.kind === 'logo') {
    const image = contain(picture, 42, 42);
    ctx.drawImage(image, Math.round(24 - image.width / 2), Math.round(24 - image.height / 2));
  } else ctx.drawImage(cover(picture, 44, 44, zoom, focusX, focusY, spine), 2, 2);
  return ctx.canvas;
}

// Artwork on the left; a plate with the name and release year on the right.
export function flatBanner(picture, title, year) {
  const ctx = canvas(256, 128), logo = picture.kind === 'logo';
  rect(ctx, 126, 13, 124, 106, 'rgba(0,0,0,.3)', 9);
  ctx.save();
  ctx.beginPath();
  ctx.roundRect(126, 10, 124, 106, 9);
  ctx.clip();
  rect(ctx, 126, 10, 124, 106, gradient(ctx, 10, 116, '#fff', '#dfe3e8'));
  rect(ctx, 126, 88, 124, 28, gradient(ctx, 88, 116, '#e57a3c', '#c9552a'));
  write(ctx, 'Virtual Console', 188, 100, font(700, 10), '#fff');
  write(ctx, 'Game Boy Advance', 188, 111, font(500, 8), '#ffe9dc');
  ctx.restore();
  ctx.strokeStyle = '#9aa2ad';
  ctx.beginPath();
  ctx.roundRect(126.5, 10.5, 123, 105, 8.5);
  ctx.stroke();
  const lines = wrap(title, 16, 3), size = lines.length < 3 && Math.max(0, ...lines.map(l => l.length)) < 14 ? 13 : 11.5;
  const step = size + 3, top = 46 - (lines.length - 1) * step / 2 + size * .35 - (year ? 4 : -3);
  lines.forEach((line, i) => write(ctx, line, 188, top + i * step, font(700, size), '#3c434e'));
  if (year) write(ctx, `Released: ${year}`, 188, 80, font(500, 10), '#6d7581');
  const image = contain(picture, ...(logo ? [116, 84] : [112, 108])), { width: w, height: h } = image;
  const x = 8 + Math.floor((112 - w) / 2), y = Math.floor((120 - h) / 2) + 2;
  if (!logo) {
    rect(ctx, x - 1, y + 2, w + 4, h + 3, 'rgba(0,0,0,.35)', 3);
    rect(ctx, x - 2, y - 2, w + 4, h + 4, '#fff', 3);
  }
  ctx.drawImage(image, x, y);
  return ctx.canvas;
}

// Screen image on top, name plate below, a strip of the plate's side at the end.
export function atlas(picture, title, year) {
  const ctx = canvas(ATLAS, ATLAS), image = contain(picture, 252, SCREEN_H - 4);
  rect(ctx, 0, 0, 256, 256, '#8d939b');
  rect(ctx, 0, 0, 256, SCREEN_H, '#0c0c10');
  ctx.drawImage(image, Math.round((256 - image.width) / 2), Math.round((SCREEN_H - image.height) / 2));
  rect(ctx, 0, PLATE_Y, 256, PLATE_H, gradient(ctx, PLATE_Y, PLATE_Y + PLATE_H, '#fff', '#cfd4da'));
  rect(ctx, 6, PLATE_Y + 6, 72, PLATE_H - 12, gradient(ctx, PLATE_Y + 6, PLATE_Y + PLATE_H - 6, '#9aa1ab', '#6b727d'), 6);
  write(ctx, 'Virtual', 42, PLATE_Y + 26, font(700, 15, 'italic'), '#fff');
  write(ctx, 'Console', 42, PLATE_Y + 43, font(700, 15, 'italic'), '#fff');
  const rows = [...wrap(title, 19, 2), ...(year ? [`Released: ${year}`] : [])], size = rows.length < 3 ? 15 : 13;
  const top = PLATE_Y + PLATE_H / 2 - (rows.length - 1) * (size + 2) / 2 + size * .36;
  rows.forEach((row, i) => write(ctx, row, 168, top + i * (size + 2), font(700, size), '#30353d'));
  const { data } = ctx.getImageData(0, 0, ATLAS, ATLAS), rgb = new Uint8Array(ATLAS * ATLAS * 3);
  for (let i = 0; i < ATLAS * ATLAS; i++) rgb.set(data.subarray(i * 4, i * 4 + 3), i * 3);
  return rgb;
}

export function fromPixels({ width, height, data }) {
  const ctx = canvas(width, height);
  ctx.putImageData(new ImageData(data, width, height), 0, 0);
  return ctx.canvas;
}

export const toBlob = source => new Promise((done, fail) => source.toBlob(blob => blob ? done(blob) : fail(new Error('The image could not be drawn')), 'image/png'));

// Browsers that resist fingerprinting hand back noise instead of the picture.
export function canvasWorks() {
  const ctx = canvas(16, 16);
  rect(ctx, 0, 0, 16, 8, '#1e5aa0');
  rect(ctx, 0, 8, 16, 8, '#c8783c');
  const { data } = ctx.getImageData(0, 0, 16, 16);
  let error = 0;
  for (let i = 0; i < data.length; i += 4) {
    const want = i < data.length / 2 ? [30, 90, 160] : [200, 120, 60];
    want.forEach((value, k) => { error += Math.abs(data[i + k] - value); });
  }
  return error / 768 < 4;
}

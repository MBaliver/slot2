// Same rules as injector/slot2app/rom.py: save names decide where saves live.
const MAX_SIZE = 32 * 1024 * 1024;
const ascii = new TextDecoder('latin1');

const TABLE = new Uint32Array(256).map((_, n) => {
  for (let k = 0; k < 8; k++) n = n & 1 ? 0xEDB88320 ^ (n >>> 1) : n >>> 1;
  return n >>> 0;
});

export function crc32(bytes) {
  let crc = 0xFFFFFFFF;
  for (let i = 0; i < bytes.length; i++) crc = TABLE[(crc ^ bytes[i]) & 255] ^ (crc >>> 8);
  return (crc ^ 0xFFFFFFFF) >>> 0;
}

export const hex8 = n => n.toString(16).toUpperCase().padStart(8, '0');
const strip = (text, chars) => {
  let a = 0, b = text.length;
  while (a < b && chars.includes(text[a])) a++;
  while (b > a && chars.includes(text[b - 1])) b--;
  return text.slice(a, b);
};
const baseName = path => path.split(/[\\/]/).pop();
const stem = path => baseName(path).replace(/(.)\.[^.]*$/, '$1');
const header = bytes => strip([...bytes].map(b => b > 127 ? '�' : String.fromCharCode(b)).join(''), '\0 ');

export function cleanTitle(name) {
  let title = name.replace(/\s*[([][^)\]]*[)\]]/g, '').trim();
  // No-Intro moves the article to the end: 'Legend of Zelda, The - ...'
  title = title.replace(/^(.*?), (The|An|A)( - |$)/, '$2 $1$3');
  return title || name;
}

export function asciiName(text, fallback = 'game') {
  return strip(text.replace(/[^A-Za-z0-9 ._\-]/g, ''), ' .').slice(0, 100) || fallback;
}

function makeRom(data, fileName) {
  if (data.length < 0xC0) throw new Error(`${fileName} is too small to be a GBA ROM`);
  if (data.length > MAX_SIZE) throw new Error(`${fileName} is larger than 32 MB, the limit for GBA`);
  // Every licensed and homebrew cartridge carries this fixed byte
  if (data[0xB2] !== 0x96) throw new Error(`${fileName} is not a GBA ROM`);
  return {
    data, stem: stem(fileName), crc: hex8(crc32(data)),
    internal: header(data.subarray(0xA0, 0xAC)), code: header(data.subarray(0xAC, 0xB0)),
  };
}

// The first .gba inside a .zip, through its central directory.
async function unzip(raw, fileName) {
  const view = new DataView(raw.buffer, raw.byteOffset, raw.byteLength);
  const bad = new Error(`Could not open ${fileName}`);
  let end = raw.length - 22;
  while (end >= 0 && view.getUint32(end, true) !== 0x06054B50) end--;
  if (end < 0) throw bad;
  let at = view.getUint32(end + 16, true);
  for (let n = view.getUint16(end + 10, true); n > 0; n--) {
    if (at + 46 > raw.length || view.getUint32(at, true) !== 0x02014B50) throw bad;
    const flags = view.getUint16(at + 8, true), method = view.getUint16(at + 10, true);
    const packed = view.getUint32(at + 20, true), size = view.getUint32(at + 24, true);
    const nameLength = view.getUint16(at + 28, true), local = view.getUint32(at + 42, true);
    const name = ascii.decode(raw.subarray(at + 46, at + 46 + nameLength));
    at += 46 + nameLength + view.getUint16(at + 30, true) + view.getUint16(at + 32, true);
    if (!/\.(gba|agb)$/i.test(name)) continue;
    if (size > MAX_SIZE) throw new Error(`${baseName(name)} is larger than 32 MB, the limit for GBA`);
    if (flags & 1) throw new Error(`${fileName} has a password`);
    const start = local + 30 + view.getUint16(local + 26, true) + view.getUint16(local + 28, true);
    const body = raw.subarray(start, start + packed);
    if (method === 0) return makeRom(body.slice(), name);
    if (method !== 8) throw new Error(`${fileName} uses a compression that is not supported`);
    const out = new Uint8Array(size);
    let filled = 0;
    const reader = new Blob([body]).stream().pipeThrough(new DecompressionStream('deflate-raw')).getReader();
    try {
      for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        if (filled + value.length > size) throw bad;
        out.set(value, filled);
        filled += value.length;
      }
    } catch { throw bad; }
    if (filled !== size) throw bad;
    return makeRom(out, name);
  }
  throw new Error(`There is no .gba file inside ${fileName}`);
}

export async function readRom(raw, fileName) {
  return raw[0] === 0x50 && raw[1] === 0x4B && raw[2] === 3 && raw[3] === 4 ? unzip(raw, fileName) : makeRom(raw, fileName);
}

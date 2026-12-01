// Game data made by tools/make-data.py, and artwork from libretro-thumbnails.
import { cleanTitle } from './rom.js';

const ART = 'https://raw.githubusercontent.com/libretro-thumbnails/Nintendo_-_Game_Boy_Advance/master';
const FOLDERS = { boxart: 'Named_Boxarts', title: 'Named_Titles', snap: 'Named_Snaps', logo: 'Named_Logos' };
let loading;

async function get(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`${path} could not be loaded`);
  return response.json();
}

function load() {
  loading ??= (async () => {
    const [list, art] = await Promise.all([get('data/games.json'), get('data/art.json')]);
    const games = list.map(([crc, name, serial, publisher, year]) => ({ crc, name, serial, publisher, year }));
    return { games, byCrc: new Map(games.map(g => [g.crc, g])),
      art: Object.fromEntries(Object.entries(art).map(([kind, names]) => [kind, new Set(names)])) };
  })().catch(() => {
    loading = null;
    throw new Error('The game database could not be loaded. Check the internet connection.');
  });
  return loading;
}

export async function identify(rom) {
  const { games, byCrc } = await load();
  if (byCrc.has(rom.crc)) return { game: byCrc.get(rom.crc), how: 'exact' };
  if (/^[A-Z0-9]{4}$/.test(rom.code)) {
    // Plain releases first: "(Rev 1)", "(Beta)" and others have longer names
    const same = games.filter(g => g.serial === rom.code).sort((a, b) => a.name.length - b.name.length);
    if (same.length) return { game: same[0], how: 'code' };
  }
  return { game: null, how: '' };
}

export async function artOptions(name) {
  const { art } = await load();
  const wanted = name.replace(/[&*/:`<>?\\|"]/g, '_');
  const base = cleanTitle(wanted).toLowerCase();
  const rank = n => [n !== wanted, !n.startsWith(wanted), /\((Beta|Proto)/.test(n)].reduce((sum, bit) => sum * 2 + bit, 0);
  return Object.keys(FOLDERS).flatMap(kind => [...art[kind]].filter(n => cleanTitle(n).toLowerCase() === base)
    .sort((a, b) => rank(a) - rank(b) || (a < b ? -1 : 1)).slice(0, 6).map(n => ({ kind, name: n })));
}

export async function search(query) {
  const { games, art } = await load();
  const words = query.toLowerCase().split(/\s+/).filter(Boolean);
  if (!words.length) return [];
  const names = [...new Set([...games.map(g => g.name), ...art.boxart])].sort();
  return names.filter(n => words.every(w => n.toLowerCase().includes(w)))
    .sort((a, b) => !a.toLowerCase().startsWith(words.join(' ')) - !b.toLowerCase().startsWith(words.join(' ')) || a.length - b.length)
    .slice(0, 30);
}

export const artUrl = (kind, name) => `${ART}/${FOLDERS[kind]}/${encodeURIComponent(name)}.png`;

// The image of one listed artwork. Some entries are links: a file with the name of the real one.
export async function artBlob(kind, name) {
  for (let turn = 0; turn < 3; turn++) {
    const response = await fetch(artUrl(kind, name)).catch(() => null);
    if (!response?.ok) break;
    const data = new Uint8Array(await response.arrayBuffer());
    if (data[0] === 0x89 && data[1] === 0x50) return new Blob([data], { type: 'image/png' });
    name = new TextDecoder().decode(data.subarray(0, 300)).trim().split('/').pop().replace(/\.png$/, '');
  }
  throw new Error('This artwork could not be loaded');
}

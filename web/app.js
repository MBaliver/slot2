import { asciiName, cleanTitle, readRom } from './core/rom.js';
import { OPTIONS, SAVE_TYPES, titleFiles, titleId } from './core/title.js';
import { makeModel, renderModel, saveModel } from './core/banner3d.js';
import * as art from './core/art.js';
import * as db from './core/db.js';

const $ = id => document.getElementById(id);
const all = (selector, action) => document.querySelectorAll(selector).forEach(action);
const games = [];
let current = null, use = 'icon', queue = Promise.resolve(), kept = null;
const KINDS = { boxart: 'Box', title: 'Title screen', snap: 'In-game', logo: 'Logo', upload: 'Your image' };

function el(tag, props = {}, ...children) { const e = Object.assign(document.createElement(tag), props); e.append(...children); return e; }
const same = (a, b) => a && b && a.kind === b.kind && a.name === b.name;
const busy = g => g.job && ['waiting', 'running'].includes(g.job.state);
const pause = () => new Promise(done => setTimeout(done));

// ---------------------------------------------------------------- files

const parts = {};
async function runtime(name) {
  parts[name] ??= fetch('runtime/' + name).then(r => {
    if (!r.ok) throw 0;
    return r.arrayBuffer();
  }).then(b => new Uint8Array(b)).catch(() => {
    delete parts[name];
    throw new Error('Part of the injector could not be loaded. Check the internet connection.');
  });
  return parts[name];
}

const pictures = new Map(), uploads = new Map();
async function picture(choice, title) {
  if (!choice) return art.placeholder(title);
  const key = choice.kind + '/' + choice.name;
  if (!pictures.has(key)) {
    const loading = (choice.kind === 'upload' ? Promise.resolve(uploads.get(choice.name)) : db.artBlob(choice.kind, choice.name)).then(art.toBitmap);
    pictures.set(key, loading);
    loading.catch(() => pictures.delete(key));
    if (pictures.size > 40) pictures.delete(pictures.keys().next().value);
  }
  return { bitmap: await pictures.get(key), kind: choice.kind };
}

async function addFiles(files) {
  for (const file of files) {
    const game = { file, spec: null, job: null, message: 'Identifying…', tone: '' };
    games.push(game); drawList();
    try {
      const { data, ...rom } = await readRom(new Uint8Array(await file.arrayBuffer()), file.name);
      const info = { title: cleanTitle(rom.stem), publisher: '', year: '', match: '', how: '', art: [], warning: '' };
      // The save name comes from the file, so a match never changes where saves are
      const saveName = asciiName(info.title, rom.code || 'game');
      try {
        const { game: entry, how } = await db.identify(rom);
        if (entry) {
          Object.assign(info, { match: entry.name, how, publisher: entry.publisher, year: entry.year, art: await db.artOptions(entry.name) });
          if (how === 'exact') info.title = cleanTitle(entry.name);
        }
      } catch (e) { info.warning = e.message; }
      if (!games.includes(game)) continue;
      const first = (...kinds) => kinds.map(k => info.art.find(a => a.kind === k)).find(Boolean) || null;
      Object.assign(game, { rom, info, art: info.art, message: '' });
      game.spec = { title: info.title, publisher: info.publisher, year: info.year, saveName, saveType: '',
        settings: Object.fromEntries(OPTIONS.map(o => [o.key, o.default])),
        icon: first('boxart', 'title', 'snap'), banner: first('title', 'snap', 'boxart'), bannerStyle: '3d', zoom: 1, focusX: .5, focusY: .5, spine: false };
      preview(game);
      if (!current) select(game);
    } catch (e) { game.message = e.name === 'NotReadableError' ? `${file.name} could not be read` : e.message; game.tone = 'bad'; }
    drawList();
  }
}

// ---------------------------------------------------------------- drawing the page

function drawList() {
  $('list').replaceChildren(...games.map(g => {
    const b = el('button', { className: 'card game', onclick: () => g.spec ? select(g) : g.tone && drop(g), title: g.spec ? '' : 'Remove' },
      g.icon ? el('img', { src: g.icon, alt: '' }) : el('i'),
      el('span', {}, g.spec ? g.spec.title : g.file.name, el('small', { className: g.tone, textContent: g.message })));
    if (g === current) b.setAttribute('aria-current', 'true');
    return b;
  }));
  const ready = games.filter(g => g.spec);
  $('all').hidden = ready.length < 2;
  $('all').disabled = ready.some(busy);
}
function drop(g) {
  games.splice(games.indexOf(g), 1);
  for (const url of [g.icon, g.bannerUrl]) if (url) URL.revokeObjectURL(url);
  release(g);
  if (g === current) { current = null; const n = games.find(x => x.spec); n ? select(n) : draw(); }
  drawList();
}
function select(g) { current = g; draw(); drawList(); }

function draw() {
  const g = current;
  $('editor').hidden = $('footer').hidden = !g; $('empty').hidden = !!g;
  $('about').classList.toggle('alone', !g);
  if (!g) return;
  const s = g.spec, i = g.info;
  for (const k of ['title', 'publisher', 'year', 'saveName', 'saveType', 'zoom', 'focusX', 'focusY']) $(k).value = s[k];
  $('spine').checked = s.spine; $('crc').textContent = g.rom.crc;
  $('note').textContent = i.warning || (i.how === 'exact' ? `Identified as ${i.match}.` :
    i.how === 'code' ? `Not in the database. Its code (${g.rom.code}) belongs to ${i.match}, so it looks like a hack or revision of it.` :
    'Not in the database. Search for artwork or add your own.');
  $('settings').replaceChildren(...OPTIONS.map(o => {
    const sel = el('select', { onchange: e => { s.settings[o.key] = +e.target.value; changed(g); } }, ...o.choices.map((c, n) => el('option', { value: n, textContent: c })));
    sel.value = s.settings[o.key];
    return el('label', { className: 'f' }, o.label, sel);
  }));
  drawArt(); drawPreview(); drawJob();
}
function thumbnail(a) {
  const img = el('img', { alt: '', loading: 'lazy' });
  // A link in the art repository is not an image by itself
  img.onerror = async () => {
    img.onerror = null;
    try { img.src = URL.createObjectURL(await db.artBlob(a.kind, a.name)); } catch { img.removeAttribute('src'); }
  };
  img.src = a.kind === 'upload' ? a.url : db.artUrl(a.kind, a.name);
  return img;
}
const region = n => { const r = [...n.matchAll(/\(([^)]*)\)/g)].map(m => m[1]); return r.length ? ' · ' + r[0] + (r.includes('Virtual Console') ? ' (VC)' : '') : ''; };
function drawArt(rebuild = true) {
  const g = current;
  all('[data-use]', b => b.setAttribute('aria-pressed', b.dataset.use === use));
  $('styles').hidden = use !== 'banner';
  all('[data-style]', b => b.setAttribute('aria-pressed', b.dataset.style === g.spec.bannerStyle));
  $('sliders').hidden = use !== 'icon' || !g.spec.icon || g.spec.icon.kind === 'logo';
  $('spineLabel').hidden = g.spec.icon?.kind !== 'boxart';
  if (rebuild) {
    const choose = a => { g.spec[use] = a; drawArt(false); changed(g); };
    const tiles = g.art.map(a => Object.assign(el('button', { onclick: () => choose(a), title: a.kind === 'upload' ? '' : a.name },
      thumbnail(a), el('span', { textContent: KINDS[a.kind] + (a.kind === 'upload' ? '' : region(a.name)) })), { choice: a }));
    const none = Object.assign(el('button', { className: 'none', onclick: () => choose(null), textContent: 'No artwork' }), { choice: null });
    const file = el('input', { type: 'file', accept: 'image/*', onchange: e => e.target.files[0] && uploadArt(g, e.target.files[0]) });
    $('arts').replaceChildren(...tiles, el('label', { className: 'upload' }, file, 'Add your own image'), none);
  }
  all('#arts button', b => b.setAttribute('aria-pressed', !!(b.choice ? same(b.choice, g.spec[use]) : !g.spec[use])));
}
async function uploadArt(g, file) {
  const target = use;
  try {
    await art.toBitmap(file);
    const name = crypto.randomUUID(), a = { kind: 'upload', name, url: URL.createObjectURL(file) };
    uploads.set(name, file);
    g.art.push(a); g.spec[target] = a;
    if (g === current) drawArt();
    changed(g);
  } catch (e) { g.job = { state: 'failed', text: e.message }; if (g === current) drawJob(); }
}
function drawPreview() {
  const g = current;
  if (!g) return;
  $('pTitle').textContent = g.spec.title; $('pPublisher').textContent = g.spec.publisher;
  for (const [id, url] of [['icon', g.icon], ['banner', g.bannerUrl]]) url ? $(id).src = url : $(id).removeAttribute('src');
  $('titleId').textContent = titleId(g.rom, asciiName(g.spec.saveName || g.spec.title.trim() || g.rom.stem));
}

// ---------------------------------------------------------------- icon and banner

async function images(g) {
  await art.loadFonts();
  const s = { ...g.spec }, title = s.title.trim() || g.rom.stem, year = s.year.replace(/\D/g, '').slice(0, 4);
  const [iconArt, bannerArt] = await Promise.all([picture(s.icon, title), picture(s.banner, title)]);
  const icon = await art.toBlob(art.icon(iconArt, s));
  if (s.bannerStyle === 'flat') return { icon, banner: await art.toBlob(art.flatBanner(bannerArt, title, year)) };
  const model = makeModel(await runtime('banner.cgfx'), art.atlas(bannerArt, title, year));
  return { icon, model, banner: await art.toBlob(art.fromPixels(renderModel(model))) };
}
async function preview(g) {
  const n = g.turn = (g.turn || 0) + 1;
  try {
    const { icon, banner } = await images(g);
    if (n !== g.turn || !games.includes(g)) return;
    const old = [g.icon, g.bannerUrl];
    g.icon = URL.createObjectURL(icon); g.bannerUrl = URL.createObjectURL(banner);
    if (g === current) drawPreview();
    drawList();
    for (const url of old) if (url) URL.revokeObjectURL(url);
  } catch (e) { if (n === g.turn && !busy(g)) { g.job = { state: 'failed', text: e.message }; if (g === current) drawJob(); } }
}
function changed(g) {
  // A finished .cia no longer matches what is on screen
  if (g.job && !busy(g)) { release(g); g.job = null; g.message = ''; g.tone = ''; if (g === current) drawJob(); drawList(); }
  g.edited = true;
  clearTimeout(g.timer); g.timer = setTimeout(() => preview(g), 250);
  if (g === current) drawPreview();
}

// ---------------------------------------------------------------- building

// Only the last .cia stays in memory; the delay lets its download finish.
function release(g) {
  const url = g.cia;
  g.cia = null;
  if (kept === g) kept = null;
  if (url) setTimeout(() => URL.revokeObjectURL(url), 60000);
}
function pack(spec) {
  return new Promise((done, fail) => {
    const worker = new Worker('worker.js', { type: 'module' });
    const end = (action, value) => { worker.terminate(); action(value); };
    worker.onmessage = ({ data }) => data.cia ? end(done, data.cia) : end(fail, new Error(data.error));
    worker.onerror = () => end(fail, new Error('The packaging tools could not be loaded. Check the internet connection.'));
    worker.postMessage(spec, [spec.romData.buffer]);
  });
}
async function makeCia(g, show) {
  if (!art.canvasWorks()) throw new Error('This browser blocks reading pictures from a page, so the icon would be wrong. Allow canvas data for this site and try again.');
  const spec = structuredClone(g.spec);
  show('Drawing the icon and banner');
  const { icon, banner, model } = await images(g);
  const bytes = async blob => new Uint8Array(await blob.arrayBuffer());
  const drawn = { 'icon.png': await bytes(icon), ...(model ? { 'banner.cgfx': saveModel(model) } : { 'banner.png': await bytes(banner) }) };
  const [elf, rsf, bios] = await Promise.all(['vc.elf', 'cia.rsf', 'bios.wav'].map(runtime));
  show('Building the .cia');
  let rom;
  try { rom = await readRom(new Uint8Array(await g.file.arrayBuffer()), g.file.name); }
  catch { throw new Error(`${g.file.name} changed or was removed. Add it again.`); }
  if (rom.crc !== g.rom.crc) throw new Error(`${g.file.name} changed. Add it again.`);
  const title = titleFiles(rom, spec, new TextDecoder().decode(rsf), { ...drawn, 'vc.elf': elf, 'bios.wav': bios });
  const cia = await pack({ ...title, romData: rom.data });
  return { cia, name: asciiName(title.title, title.saveName) + '.cia' };
}
function build(g) {
  if (busy(g)) return;
  release(g);
  g.edited = false;
  g.job = { state: 'waiting', text: 'Waiting' }; mark(g);
  // One at a time, in order
  queue = queue.then(async () => {
    if (!games.includes(g)) return;
    g.edited = false;
    const show = text => { g.job = { state: 'running', text }; mark(g); };
    try {
      const { cia, name } = await makeCia(g, show);
      if (kept) { const last = kept; release(last); if (last === current) drawJob(); }
      g.cia = URL.createObjectURL(new Blob([cia], { type: 'application/octet-stream' })); g.ciaName = name; kept = g;
      g.job = { state: 'done', text: 'Ready' };
      el('a', { href: g.cia, download: name }).click();
    } catch (e) { g.job = { state: 'failed', text: e.message }; }
    mark(g);
    await pause();
  });
}
function mark(g) {
  g.message = g.job.state === 'failed' ? 'Failed' : g.job.text;
  g.tone = { done: 'ok', failed: 'bad' }[g.job.state] || '';
  drawList(); if (g === current) drawJob();
}
function drawJob() {
  const g = current, j = g?.job;
  if (!g) return;
  const b = !!busy(g), state = $('state'), fresh = !!g.cia && !b && !g.edited;
  state.className = 'state ' + ({ done: 'ok', failed: 'bad' }[j?.state] || '');
  state.querySelector('p').textContent = j ? j.text : '';
  state.querySelector('progress').hidden = !b;
  $('build').disabled = $('remove').disabled = b;
  $('save').hidden = !fresh; $('build').hidden = fresh;
  if (fresh) { $('save').href = g.cia; $('save').download = g.ciaName; }
  $('build').textContent = j?.state === 'failed' ? 'Try again' : 'Build .CIA';
}

// ---------------------------------------------------------------- controls

for (const k of ['title', 'publisher', 'year', 'saveName']) $(k).oninput = e => { current.spec[k] = e.target.value; changed(current); if (k === 'title') drawList(); };
$('saveType').onchange = e => { current.spec.saveType = e.target.value; changed(current); };
for (const k of ['zoom', 'focusX', 'focusY']) $(k).oninput = e => { current.spec[k] = +e.target.value; changed(current); };
$('spine').onchange = e => { current.spec.spine = e.target.checked; changed(current); };
all('[data-use]', b => b.onclick = () => { use = b.dataset.use; drawArt(false); });
all('[data-style]', b => b.onclick = () => { current.spec.bannerStyle = b.dataset.style; drawArt(false); changed(current); });
all('[data-close]', b => b.onclick = () => b.closest('dialog').close());
$('build').onclick = () => build(current);
$('remove').onclick = () => drop(current);
$('all').onclick = () => games.filter(g => g.spec).forEach(build);
$('files').onchange = e => { addFiles([...e.target.files]); e.target.value = ''; };
addEventListener('dragover', e => { e.preventDefault(); document.body.classList.add('over'); });
addEventListener('dragleave', e => { if (!e.relatedTarget) document.body.classList.remove('over'); });
addEventListener('drop', e => {
  e.preventDefault(); document.body.classList.remove('over');
  const files = [...e.dataTransfer.files], found = files.filter(f => f.type.startsWith('image/'));
  if (current && found[0]) uploadArt(current, found[0]);
  addFiles(files.filter(f => !found.includes(f)));
});

// The address of the 3DS is the only thing kept between visits
const HOST = 'slot2-host', OLD_HOST = 'vc-injector-host';
let host = '3ds.local';
try { host = localStorage.getItem(HOST) || localStorage.getItem(OLD_HOST) || host; } catch {}
const showHost = () => { $('open3ds').href = `http://${host}/`; };
$('consoleButton').onclick = () => { $('host').value = host; $('hostError').textContent = ''; $('consoleDialog').showModal(); };
$('consoleForm').onsubmit = e => {
  e.preventDefault();
  const value = $('host').value.trim().replace(/^http:\/\//, '').replace(/\/$/, '') || '3ds.local';
  if (!/^[A-Za-z0-9.-]+(:\d{1,5})?$/.test(value)) { $('hostError').textContent = 'Type an address such as 3ds.local or 192.168.0.20'; return; }
  host = value;
  try { localStorage.setItem(HOST, host); } catch {}
  showHost(); $('consoleDialog').close();
};
showHost();

$('searchButton').onclick = () => { $('searchDialog').showModal(); $('query').focus(); };
let timer;
$('query').oninput = e => { clearTimeout(timer); timer = setTimeout(async () => {
  const q = e.target.value;
  let names = [], text = 'No game found';
  try { names = await db.search(q); } catch (error) { text = error.message; }
  if (q !== $('query').value) return;
  $('found').replaceChildren(...(names.length || !q.trim() ? names.map(n => el('button', { textContent: n, onclick: () => useArtOf(n) })) : [el('p', { className: 'hint', textContent: text })]));
}, 200); };
async function useArtOf(name) {
  const g = current, found = await db.artOptions(name).catch(() => []);
  g.art = [...found, ...g.art.filter(a => !found.some(b => same(a, b)))];
  if (found[0]) { g.spec.icon = g.spec.banner = found[0]; changed(g); }
  $('searchDialog').close();
  if (g === current) { drawArt(); $('arts').scrollTop = 0; }
}
$('saveType').replaceChildren(...Object.entries(SAVE_TYPES).map(([value, textContent]) => el('option', { value, textContent })));

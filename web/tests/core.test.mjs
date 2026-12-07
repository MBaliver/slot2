// node --test web/tests    (tests that need built files are skipped without them)
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import test from 'node:test';
import zlib from 'node:zlib';
import { asciiName, cleanTitle, crc32, readRom } from '../core/rom.js';
import { makeRsf, settingsIni, titleFiles, titleId, uniqueId } from '../core/title.js';
import { makeModel, renderModel, saveModel } from '../core/banner3d.js';
import { packageTitle } from '../core/package.js';

const root = path.resolve(import.meta.dirname, '../..'), site = path.join(root, '_site'), runtime = path.join(root, 'injector/runtime');
const has = (...files) => files.every(file => fs.existsSync(file)) ? false : 'not built';
const read = file => new Uint8Array(fs.readFileSync(file));
const python = (code, options) => execFileSync('python3', ['-c', code], { cwd: path.join(root, 'injector'), maxBuffer: 1 << 26, ...options });

function fakeRom(size = 0x10000, internal = 'TEST', code = 'ATSE') {
  const data = new Uint8Array(size);
  data.set(new TextEncoder().encode(internal), 0xA0);
  data.set(new TextEncoder().encode(code), 0xAC);
  data[0xB2] = 0x96;
  return data;
}
function zip(name, data, method = 8) {
  const body = method ? zlib.deflateRawSync(data) : Buffer.from(data), n = Buffer.from(name);
  const local = Buffer.alloc(30), central = Buffer.alloc(46), end = Buffer.alloc(22);
  local.writeUInt32LE(0x04034B50); local.writeUInt16LE(method, 8); local.writeUInt16LE(n.length, 26);
  central.writeUInt32LE(0x02014B50); central.writeUInt16LE(method, 10); central.writeUInt32LE(body.length, 20);
  central.writeUInt32LE(data.length, 24); central.writeUInt16LE(n.length, 28);
  end.writeUInt32LE(0x06054B50); end.writeUInt16LE(1, 10); end.writeUInt32LE(30 + n.length + body.length, 16);
  return new Uint8Array(Buffer.concat([local, n, body, central, n, end]));
}

test('title IDs stay the same as the injector made before', () => {
  for (const [code, internal, save, id] of [
    ['A9BE', 'MEDABOTSRKSV', 'Medabots - Rokusho Version', '000400000A65E100'],
    ['A9BE', 'MEDABOTSRKSV', 'Medabots - Rokusho Expansion', '000400000A73DB00'],
    ['BPRE', 'POKEMON FIRE', 'Pokemon Anime Version v2.0.2', '000400000A087700'],
  ]) assert.equal(titleId({ code, internal }, save), id);
});

test('reads .gba and .zip files', async () => {
  const data = fakeRom();
  for (const [raw, name] of [[data, 'Game (U).gba'], [zip('dir/Game (U).gba', data), 'x.zip'], [zip('Game (U).GBA', data, 0), 'x.zip']]) {
    const rom = await readRom(raw, name);
    assert.deepEqual([rom.stem, rom.internal, rom.code], ['Game (U)', 'TEST', 'ATSE']);
    assert.equal(rom.crc, zlib.crc32(data).toString(16).toUpperCase().padStart(8, '0'));
    assert.deepEqual(rom.data, data);
  }
  await assert.rejects(readRom(new Uint8Array(0x1000), 'a.gba'), /not a GBA ROM/);
  await assert.rejects(readRom(new Uint8Array(4), 'a.gba'), /too small/);
  await assert.rejects(readRom(zip('a.txt', data), 'a.zip'), /no .gba/);
  await assert.rejects(readRom(zip('a.gba', data).subarray(0, 60), 'a.zip'), /Could not open/);
});

test('names match the Python app', () => {
  const names = ['Legend of Zelda, The - A Link (U) [!]', 'Medabots - Rokusho Version (U)', '(U)', 'Pokémon: Édition  ', '  .hidden. ', 'ação', '', 'a'.repeat(120)];
  const expected = JSON.parse(python('import json,sys\nfrom slot2app import rom\nprint(json.dumps([[rom.clean_title(n),rom.ascii_name(n)] for n in json.load(sys.stdin)]))',
    { input: JSON.stringify(names) }));
  assert.deepEqual(names.map(n => [cleanTitle(n), asciiName(n)]), expected);
});

test('settings match the Python app', () => {
  const rom = { code: 'ATSE', internal: 'TEST' }, settings = { screen: 2, ffspeed: 0, night: 1 };
  assert.equal(settingsIni(rom, settings, 'FLASH1M', 'abc'),
    python(`from slot2app import build\nclass R: code="ATSE"\nprint(build.settings_ini(R,${JSON.stringify(settings)},"FLASH1M","abc"),end="")`).toString());
  assert.throws(() => settingsIni(rom, { screen: 9 }, '', 'a'));
  assert.equal(crc32(new TextEncoder().encode('123456789')), 0xCBF43926);
});

const template = path.join(runtime, 'cia.rsf');
test('RSF matches the Python app', { skip: has(template) }, () => {
  const rom = { code: 'ATSE', internal: 'TEST' };
  assert.equal(makeRsf(fs.readFileSync(template, 'utf8'), rom, 'A Title', uniqueId(rom, 'x')).replace(/[ \t]+$/gm, ''),
    python('from slot2app import build\nclass R: code="ATSE";internal="TEST"\nprint(build._rsf(R,"A Title",build.unique_id(R,"x"),"romfs"),end="")').toString().replace(/[ \t]+$/gm, ''));
});

const base = path.join(runtime, 'banner.cgfx');
const atlas = Uint8Array.from({ length: 256 * 256 * 3 }, (_, i) => (i * 7) & 255);
test('3D banner is byte-identical to the Python app', { skip: has(base) }, () => {
  const model = makeModel(read(base), atlas);
  const expected = python('import sys\nfrom slot2app import banner3d\nbanner3d._atlas=lambda *a: bytes((i*7)&255 for i in range(196608))\nsys.stdout.buffer.write(banner3d.save(banner3d.make(b"","","")))');
  assert.ok(Buffer.from(saveModel(model)).equals(expected));
  assert.ok(renderModel(model).data.some(value => value));
});

const wasm = ['bannertool', 'makerom'].map(tool => path.join(site, `wasm/${tool}.mjs`));
const elf = path.join(runtime, 'vc.elf');
test('builds a .cia, equal to the native tools', { skip: has(...wasm, elf, base) }, async t => {
  const [bannertool, makerom] = await Promise.all(wasm.map(async file => (await import(file)).default));
  const rom = await readRom(fakeRom(0x40000), 'Test Game.gba');
  const png = read(path.join(root, 'web/tests/icon.png'));
  const title = titleFiles(rom, { title: 'Test Game', publisher: 'Test', saveName: 'Test Game', saveType: '', settings: {} }, fs.readFileSync(template, 'utf8'),
    { 'icon.png': png, 'banner.cgfx': saveModel(makeModel(read(base), atlas)), 'vc.elf': read(elf), 'bios.wav': read(path.join(runtime, 'bios.wav')) });
  const cia = Buffer.from(await packageTitle({ bannertool, makerom }, title));
  const id = Buffer.from(titleId(rom, 'Test Game'), 'hex');
  assert.ok(cia.includes(id), 'title ID is inside');
  assert.ok(cia.includes(Buffer.from('ATSE')), 'ROM is inside');
  if (has(path.join(runtime, 'makerom'))) return t.diagnostic('no native makerom to compare with');
  const work = fs.mkdtempSync(path.join(os.tmpdir(), 'vc-'));
  try {
    fs.mkdirSync(path.join(work, 'romfs'));
    for (const [name, data] of Object.entries(title.files)) fs.writeFileSync(path.join(work, name), data);
    const run = (tool, ...args) => execFileSync(path.join(runtime, tool), args, { cwd: work, stdio: 'pipe' });
    run('bannertool', 'makesmdh', '-s', 'Test Game', '-l', 'Test Game', '-p', 'Test', '-i', 'icon.png', '-o', 'icon.smdh');
    run('bannertool', 'makebanner', '-ci', 'banner.cgfx', '-a', 'bios.wav', '-o', 'banner.bnr');
    run('makerom', '-f', 'cia', '-o', 'game.cia', '-rsf', 'game.rsf', '-target', 't', '-exefslogo', '-elf', 'vc.elf',
      '-icon', 'icon.smdh', '-banner', 'banner.bnr', '-major', '1', '-minor', '0', '-micro', '0');
    const native = fs.readFileSync(path.join(work, 'game.cia'));
    // makerom stores the files in the order the folder lists them, which depends on the file system
    const listed = JSON.parse(python(`import json,os\nprint(json.dumps(os.listdir(${JSON.stringify(path.join(work, 'romfs'))})))`));
    const files = { ...Object.fromEntries(listed.map(name => [`romfs/${name}`, title.files[`romfs/${name}`]])), ...title.files };
    const again = Buffer.from(await packageTitle({ bannertool, makerom }, { ...title, files }));
    assert.equal(again.length, native.length);
    // The ticket and TMD hold random numbers; the game itself starts at 0x3900
    assert.ok(again.subarray(0x3900).equals(native.subarray(0x3900)));
  } finally { fs.rmSync(work, { recursive: true }); }
});

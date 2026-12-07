// Same rules as injector/slot2app/build.py.
import { crc32, hex8, asciiName } from './rom.js';

export const SAVE_TYPES = { '': 'Automatic', SRAM: 'SRAM', SRAM512: 'SRAM 512K', EEPROM: 'EEPROM',
  EEPROM512: 'EEPROM 512', FLASH512: 'Flash 512K', FLASH1M: 'Flash 1M', NONE: 'None' };
// Same order, choices and defaults as the Options page in vc-ui.c
export const OPTIONS = [
  { key: 'screen', label: 'Screen Size', choices: ['Pixel perfect', 'Fit', 'Stretch'], default: 1 },
  { key: 'filter', label: 'Filter', choices: ['Sharp', 'Smooth'], default: 0 },
  { key: 'ghosting', label: 'Ghosting', choices: ['Off', 'On'], default: 0 },
  { key: 'zr', label: 'ZR Button', choices: ['Hold for fast forward', 'Toggle fast forward', 'Off'], default: 0 },
  { key: 'zl', label: 'ZL Button', choices: ['Quick Save', 'Off'], default: 0 },
  { key: 'cstick', label: 'C-Stick', choices: ['Change slot', 'Off'], default: 0 },
  { key: 'bottom', label: 'Touch Screen', choices: ['Controls', 'Dimmed', 'Off'], default: 0 },
  { key: 'ffspeed', label: 'Fast Forward', choices: ['2x', '3x', '4x'], default: 2 },
  { key: 'night', label: 'Night Mode', choices: ['Off', 'On'], default: 0 },
];
const SERVICES = ['gsp::Lcd', 'ir:rst'];
const utf8 = new TextEncoder();
const validCode = code => /^[A-Z0-9]{4}$/.test(code);

export const uniqueId = (rom, saveName) =>
  (0xA0000 | (crc32(utf8.encode(rom.code + rom.internal + saveName + '.gba')) & 0xFFFF)) >>> 0;
export const titleId = (rom, saveName) => '00040000' + hex8(uniqueId(rom, saveName) * 256);

export function settingsIni(rom, settings, saveType, stamp) {
  if (!(saveType in SAVE_TYPES)) throw new Error('Unknown save type');
  const lines = [`stamp=${stamp}`, `code=${validCode(rom.code) ? rom.code : ''}`];
  if (saveType) lines.push(`savetype=${saveType}`);
  for (const option of OPTIONS) {
    const value = settings[option.key] ?? option.default;
    if (!(value in option.choices)) throw new Error(`Invalid value for ${option.label}`);
    lines.push(`${option.key}=${value}`);
  }
  return lines.join('\n') + '\n';
}

export function makeRsf(template, rom, title, id) {
  const replace = (pattern, line) => {
    if (!pattern.test(template)) throw new Error('cia.rsf is not the expected file');
    template = template.replace(pattern, () => line);
  };
  replace(/^[ \t]*Title\s*:.*$/m, `  Title : "${asciiName(title, 'mGBA').slice(0, 8)}"`);
  replace(/^[ \t]*ProductCode\s*:.*$/m, `  ProductCode : "CTR-P-${validCode(rom.code) ? rom.code : 'MGBA'}"`);
  replace(/^[ \t]*UniqueId\s*:.*$/m, `  UniqueId : 0x${id.toString(16).toUpperCase().padStart(5, '0')}`);
  replace(/^#RomFs:[ \t]*$/m, 'RomFs:');
  replace(/^[ \t]*#RootPath[ \t]*:.*$/m, '  RootPath : "romfs"');
  for (const service of SERVICES) {
    if (!template.includes(`- ${service}\n`)) template = template.replace('   - ir:u\n', `   - ir:u\n   - ${service}\n`);
  }
  return template;
}

// Everything the packaging tools need, as {path: bytes or text}.
export function titleFiles(rom, spec, template, images) {
  const title = spec.title.trim() || rom.stem;
  const saveName = asciiName(spec.saveName || title);
  return {
    title, saveName, publisher: spec.publisher.trim() || 'Unknown',
    files: {
      [`romfs/${saveName}.gba`]: rom.data,
      'romfs/filename': `${saveName}.gba`,
      'romfs/title': title,
      'romfs/vc.ini': settingsIni(rom, spec.settings, spec.saveType, Date.now().toString(16)),
      'game.rsf': makeRsf(template, rom, title, uniqueId(rom, saveName)),
      ...images,
    },
  };
}

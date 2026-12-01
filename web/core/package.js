// Runs bannertool and makerom (WebAssembly) on the files of one title.
async function run(load, args, files, output) {
  const log = [];
  const module = await load({ print: line => log.push(line), printErr: line => log.push(line) });
  const { FS } = module;
  FS.mkdir('/work');
  FS.chdir('/work');
  const folders = new Set();
  for (const [path, data] of Object.entries(files)) {
    const folder = path.includes('/') && path.split('/')[0];
    if (folder && !folders.has(folder)) { FS.mkdir(folder); folders.add(folder); }
    FS.writeFile(path, data);
  }
  let code;
  try { code = module.callMain(args); } catch (error) { code = error.status ?? error; }
  if (code) throw new Error(`Packaging failed (${code}): ${log.join(' ').slice(-300)}`);
  return FS.readFile(output);
}

// tools: {bannertool, makerom}, the functions exported by the WebAssembly modules
export async function packageTitle(tools, { title, publisher, files }) {
  const short = text => [...text].slice(0, 63).join('');
  const only = (...names) => Object.fromEntries(names.map(name => [name, files[name]]));
  const banner = files['banner.cgfx'] ? 'banner.cgfx' : 'banner.png';
  const smdh = await run(tools.bannertool, ['makesmdh', '-s', short(title), '-l', [...title].slice(0, 127).join(''),
    '-p', short(publisher), '-i', 'icon.png', '-o', 'icon.smdh'], only('icon.png'), 'icon.smdh');
  const bnr = await run(tools.bannertool, ['makebanner', banner === 'banner.cgfx' ? '-ci' : '-i', banner,
    '-a', 'bios.wav', '-o', 'banner.bnr'], only(banner, 'bios.wav'), 'banner.bnr');
  const inside = Object.fromEntries(Object.entries(files).filter(([path]) => path.startsWith('romfs/')));
  return run(tools.makerom, ['-f', 'cia', '-o', 'game.cia', '-rsf', 'game.rsf', '-target', 't', '-exefslogo',
    '-elf', 'vc.elf', '-icon', 'icon.smdh', '-banner', 'banner.bnr', '-major', '1', '-minor', '0', '-micro', '0'],
    { ...inside, ...only('game.rsf', 'vc.elf'), 'icon.smdh': smdh, 'banner.bnr': bnr }, 'game.cia');
}

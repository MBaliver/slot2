# How it works

## Inside the `.cia`

| File in romfs | Content |
| --- | --- |
| `<save name>.gba` | The ROM |
| `filename` | Its file name. When this file exists, the emulator boots straight into it |
| `title` | Name of the game, UTF-8 |
| `vc.ini` | Settings chosen in the injector |

`vc.ini` starts with `stamp`, which differs in every build, then `code` (game code), an optional `savetype` (`SRAM`, `SRAM512`, `EEPROM`, `EEPROM512`, `FLASH512`, `FLASH1M`, `NONE`) and one `name=index` line for each option of `OPTIONS` in `injector/vcinject/build.py`. That list must match `_optionKeys`, `_optionCounts` and `_optionDefaults` in `vc-ui.c`.

Changes made on the console go to `sdmc:/mGBA/forwarders/<save name>.vc`, which is ignored when its stamp is not the one in the `.cia`.

## Identity of a title

- `uniqueId = 0xA0000 | (crc32(code + internal title + save name + ".gba") & 0xFFFF)`
- `titleId = "00040000" + hex8(uniqueId << 8)`
- The save name comes from the file name (tags removed, ASCII only), not from the title, so renaming a game keeps its saves.

Two games can share the 16 bits. Nothing warns about it yet.

## 3D banner

`banner3d.py` edits `banner.cgfx`, the 3D model that ships with mGBA: six unlit meshes with one texture each. A and B share one mesh, which frees a mesh and a texture for the game's picture and the name plate. The console is made smaller and tilted, the textures become RGB565, and `bannertool makebanner -ci` packs the result. It has no animation. The preview is a small software renderer in the same file.

## Web version

`web/` repeats the app's logic in JavaScript modules, with no bundler: `core/rom.js`, `title.js`, `db.js`, `art.js` (canvas instead of librsvg and FFmpeg), `cgfx.js` and `banner3d.js`. A worker runs `makerom` and `bannertool`, compiled to WebAssembly by `tools/build-wasm.sh`, and ends after each build.

- ROMs are read in place and never sent anywhere. Artwork comes from raw.githubusercontent.com; a Content-Security-Policy blocks any other connection. Only the address of the 3DS is kept, in localStorage.
- `tools/make-data.py` writes the game list and the artwork index that the page loads.
- Rules shared with the app (names, Title IDs, `vc.ini`, RSF, 3D banner) must change in both. `web/tests` compares them, and compares the `.cia` with the native tools.
- The icon and the banner's text are drawn by the browser, so they are not pixel-identical to the app's.
- `.github/workflows/pages.yml` builds all of it from source and deploys it.
- One-click install is missing because 3dsDL has no CORS headers and is plain HTTP, which an HTTPS page may not reach.

## 3dsDL

The client checks `/api/status`, asks for access, sends the file to `/cias/vc-injector/`, compares its CRC32, installs it, waits for the result and deletes the copy.

## Tests in Azahar

`makerom -ciatocci game.cia -o game.3ds` makes a file Azahar opens. With an empty `sdmc:/mgba/vc_devcmd`, `tools/devcmd.py` presses buttons, touches the screen and takes captures; wait for the game to boot before sending commands. `tools/frame-shots.py` frames them for the README. `docs/demo/fake-3dsdl.py ok|fail|deny` stands in for a console on port 8700.

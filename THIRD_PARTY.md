# Third-party software and data

| What | Where | License |
| --- | --- | --- |
| [mGBA](https://github.com/mgba-emu/mgba), commit `134f589`, changed by `emulator/mgba-vc.patch` | Emulator, `banner.cgfx`, `bios.wav`, `cia.rsf` | MPL-2.0 |
| mGBA's bundled libraries, libctru, citro3d, zlib, libpng, newlib | Linked into the emulator | Their own (see mGBA and devkitPro) |
| `devcmd.c`, `devcmd.h`, `tools/devcmd.py` | Test driver from [NFSU2-3DSUI](https://github.com/MBaliver/NFSU2-3DSUI), same author | GPL-3.0 |
| [makerom](https://github.com/3DSGuy/Project_CTR) v0.19.0 | Release zip; web page, as WebAssembly | MIT; its parts below |
| [bannertool](https://github.com/Epicpkmn11/bannertool) v1.2.2, with stb_image and stb_vorbis (public domain) | Release zip; web page, as WebAssembly | MIT |
| BLZ (CUE), in makerom | makerom | GPL-3.0-or-later |
| mbed TLS, libyaml, in makerom | makerom | Apache-2.0, MIT |
| [Emscripten](https://emscripten.org) 7.0.1 runtime | Web page | MIT |
| [Inter](https://rsms.me/inter) | `web/fonts` | OFL-1.1 |
| [Lucide](https://lucide.dev) icons | `vc-icons.h`, `tools/make-icons.py` | ISC (portions MIT, Feather) |
| [libretro-database](https://github.com/libretro/libretro-database) | Downloaded when used; the web page serves a reduced copy made by `tools/make-data.py` | CC-BY-SA-4.0 |
| [libretro-thumbnails](https://github.com/libretro-thumbnails) | Downloaded when used | Artwork belongs to its owners |

The built emulator (`vc.elf`) contains `devcmd`, so as a whole it is distributed under GPL-3.0. mGBA's own files stay under MPL-2.0.

The complete source is at <https://github.com/MBaliver/slot2>. The changes to mGBA are in [`emulator/mgba-vc.patch`](https://github.com/MBaliver/slot2/blob/master/emulator/mgba-vc.patch); `emulator/build.sh` fetches mGBA commit `134f589`, applies the patch and builds the emulator.

makerom contains BLZ, so its binaries, native and WebAssembly, are covered by GPL-3.0 as a whole. The exact commits and the build of the WebAssembly versions are in `tools/build-wasm.sh`; the native ones are the official releases, pinned in `tools/fetch-3ds-tools.sh`.

License texts are in `docs/licenses`.

3dsDL (GPL-3.0) is used only over HTTP; none of its code is here.

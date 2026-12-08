<div align="center">

# Slot2 — mGBA for New 3DS

*An mGBA frontend for New 3DS that turns each GBA backup into its own HOME Menu title, with a touch screen panel*

<p>
  <a href="https://github.com/MBaliver/slot2/releases">
    <img src="https://img.shields.io/github/v/release/MBaliver/slot2?include_prereleases&label=Download&style=for-the-badge&color=E57A3C&labelColor=14171C" alt="Download Latest Release">
  </a>
  <a href="https://mbaliver.github.io/slot2/">
    <img src="https://img.shields.io/badge/Web-Open-E57A3C?style=for-the-badge&labelColor=14171C" alt="Open the web version">
  </a>
  <img src="https://img.shields.io/badge/Platform-New%203DS%20%2F%202DS%20XL-2A3038?style=for-the-badge&labelColor=14171C" alt="New 3DS Only">
  <a href="https://github.com/mgba-emu/mgba">
    <img src="https://img.shields.io/badge/Emulator-mGBA-2A3038?style=for-the-badge&labelColor=14171C" alt="Based on mGBA">
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MPL--2.0-2A3038?style=for-the-badge&labelColor=14171C" alt="MPL-2.0 License">
  </a>
</p>

<p>
  <strong>🇺🇸 English</strong> &nbsp;·&nbsp; <a href="README.pt-BR.md"><strong>🇧🇷 Português (Brasil)</strong></a>
</p>

<br>

<a href="#screenshots">
  <img src="docs/screenshots/hero-showcase.png" alt="Slot2 on New 3DS — pause menu, in-game touch controls and restore points" width="100%">
</a>

<p>
  <sub><em>Dual-screen captures from the Azahar emulator: pause menu, in-game touch controls and restore points in Night Mode. The game is Sunset Sail, a demo made for this project.</em></sub>
</p>

<p>
  <a href="#screenshots"><strong>Screenshots</strong></a> &nbsp;•&nbsp;
  <a href="#features"><strong>Features</strong></a> &nbsp;•&nbsp;
  <a href="#how-to-use"><strong>How to Use</strong></a> &nbsp;•&nbsp;
  <a href="#controls--options"><strong>Controls</strong></a> &nbsp;•&nbsp;
  <a href="#building-from-source"><strong>Build from Source</strong></a>
</p>

</div>

---

Slot2 takes a Game Boy Advance backup and builds a **`.cia`** with its own icon, banner and settings. The title boots straight into the game on a customized [mGBA](https://github.com/mgba-emu/mgba), and the lower screen becomes a touch panel with **fast forward, four restore point slots and options**.

There are two ways to use it. The [**web version**](https://mbaliver.github.io/slot2/) needs no installation: it identifies the ROM, finds the artwork and builds the `.cia` inside the browser. The **Linux app** does the same and also installs on the 3DS over Wi-Fi through [3dsDL](https://github.com/ankushKun/3dsDL). **No games are included, and your ROMs are never uploaded: they only go to your 3DS.**

> [!IMPORTANT]
> **Known freeze on real hardware.** The first title tried on a real console started and played, then froze it completely, and the console had to be powered off by force. The cause is still unknown. Until it is found, expect freezes, save inside the game often and try one title first. The 3D banner has not been ruled out: the **Flat** banner avoids it. Everything else was tested only in the Azahar emulator.

---

## Screenshots

### On the 3DS

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-controls.png" alt="Touch controls during the game" width="265"><br>
      <strong>Touch Controls</strong><br>
      <sub>Create and load restore points without pausing</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-menu.png" alt="Pause menu" width="265"><br>
      <strong>Menu</strong><br>
      <sub>Resume, restore points, reset, slots and options</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-slots.png" alt="All restore points" width="265"><br>
      <strong>Restore Points</strong><br>
      <sub>Four slots with pictures, date and time</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-load-confirm.png" alt="Load asking for a second tap" width="265"><br>
      <strong>No Dialogs</strong><br>
      <sub>Tap again within 5 seconds to confirm</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-fast-forward.png" alt="Fast forward turned on" width="265"><br>
      <strong>Fast Forward</strong><br>
      <sub>2x, 3x or 4x, by touch or ZR</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-hidden.png" alt="Hidden controls" width="265"><br>
      <strong>Hide</strong><br>
      <sub>A dark lower screen while you play</sub>
    </td>
  </tr>
</table>

### Night Mode

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/screenshots/night-controls.png" alt="Touch controls in Night Mode" width="265"><br>
      <strong>Touch Controls</strong><br>
      <sub>Dark theme for the whole lower screen</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/night-slots.png" alt="Restore points in Night Mode" width="265"><br>
      <strong>Restore Points</strong><br>
      <sub>Same layout, easier on the eyes</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/night-options-screen.png" alt="Screen options" width="265"><br>
      <strong>Options</strong><br>
      <sub>Saved separately for every game</sub>
    </td>
  </tr>
</table>

### Injector

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-banner-3d.png" alt="Injector with the 3D banner preview" width="400"><br>
      <strong>3D Banner</strong><br>
      <sub>The game on the screen of a 3D console</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-icon.png" alt="Icon artwork and framing" width="400"><br>
      <strong>Icon</strong><br>
      <sub>Box art, title screen, logo or your own image</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-settings.png" alt="Settings of the game" width="400"><br>
      <strong>Settings</strong><br>
      <sub>How the game starts, plus save name and type</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-installed.png" alt="Title installed on the 3DS" width="400"><br>
      <strong>Build & Install</strong><br>
      <sub>Straight to the 3DS, or as a .cia file</sub>
    </td>
  </tr>
</table>

<details>
<summary><strong>More screenshots — confirmations, options, flat banner and dark theme</strong></summary>
<br>

<table>
  <tr>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-zl-confirm.png" alt="ZL Quick Save asking for confirmation" width="255"><br>
      <strong>ZL Quick Save</strong><br>
      <sub>Asks before replacing a slot</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-reset-confirm.png" alt="Reset asking for confirmation" width="255"><br>
      <strong>Reset</strong><br>
      <sub>Same second tap</sub>
    </td>
    <td align="center" width="33%">
      <img src="docs/screenshots/day-options-controls.png" alt="Control options" width="255"><br>
      <strong>Control Options</strong><br>
      <sub>ZR, ZL and C-Stick</sub>
    </td>
  </tr>
</table>

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-banner-flat.png" alt="Flat banner" width="400"><br>
      <strong>Flat Banner</strong><br>
      <sub>Artwork and a name plate</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/editor-night.png" alt="Injector in the dark theme" width="400"><br>
      <strong>Dark Theme</strong><br>
      <sub>Follows the system</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshots/web-built.png" alt="Web version with a finished title" width="400"><br>
      <strong>Web Version</strong><br>
      <sub>Builds the .cia in the browser</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshots/web-night.png" alt="Web version in the dark theme" width="400"><br>
      <strong>Web Version, Dark Theme</strong><br>
      <sub>Same editor, nothing to install</sub>
    </td>
  </tr>
</table>

</details>

<sub>Injector captures use a simulated 3dsDL. The lower-screen font is Azahar's substitute; a real console uses its own.</sub>

---

## Features

| Area | What it does |
| --- | --- |
| **Identification** | Finds title, publisher and year by CRC32 in the No-Intro data from libretro. Hacks and revisions are matched by their game code. |
| **Artwork** | Box art, title screens, snapshots and logos from libretro-thumbnails, art from any other game, or your own image. Icon with zoom and position. |
| **HOME Menu banner** | A 3D console (mGBA's model) with the game on its screen over a plate with name and year, or a flat picture. |
| **Touch screen** | Restore points with pictures, fast forward, pause menu, hidden mode with a dark screen, and Night Mode. Load, replace, reset and delete confirm with a second tap. |
| **Per-game settings** | Chosen in the injector, changeable on the console and kept next to the saves of that game. |
| **Install** | Sends, checks and installs through 3dsDL over Wi-Fi. If it fails, the finished `.cia` is still there to download. |
| **Web version** | Runs on GitHub Pages, with makerom and bannertool as WebAssembly. Same titles, without one-click install. |
| **Batch and CLI** | Several ROMs at once in the browser, or, with the app, everything from the command line. |

---

## Requirements

> [!IMPORTANT]
> **New Nintendo 3DS / New 3DS XL / New 2DS XL only**, with Custom Firmware (**Luma3DS**). The `.cia` files do not run on an original 3DS, 3DS XL or 2DS.

- **Your own GBA backups** (`.gba`, or `.zip` holding one).
- **Web version:** a recent desktop browser. Tested in Firefox.
- **Windows and macOS:** use the [**web version**](https://mbaliver.github.io/slot2/). The app is built only for Linux; there is no Windows or macOS app.
- **Linux app:** a **Linux x86_64** PC with **Python 3.11+**, `ffmpeg` and `rsvg-convert` (package `librsvg` or `librsvg2-bin`), and glibc 2.38 or newer (Ubuntu 24.04, Debian 13, Fedora 39). Other systems were not tested.
- Optional, to install over Wi-Fi: [**3dsDL**](https://github.com/ankushKun/3dsDL) on the 3DS.

---

## How to Use

### In the browser

1. Open [**mbaliver.github.io/slot2**](https://mbaliver.github.io/slot2/) and drop your ROMs on the page.
2. Check title, artwork and settings, then choose **Build .CIA**.
3. **Open 3dsDL** takes you to the page of your 3DS, where the file can be sent and installed. **3DS address** changes where it points. Or copy the file to the SD card and install it with any title manager.

A title built here and one built by the app share the same Title ID and saves, as long as the *Save file name* is the same.

### Linux app, with install over Wi-Fi

1. Download **`slot2-linux-x86_64.zip`** from the [**Releases**](https://github.com/MBaliver/slot2/releases) page and extract it.
2. Run it. The injector opens in your browser:
   ```bash
   ./slot2/slot2
   ```
3. Drop your ROMs on the page. Check title, artwork and settings.
4. Choose one:
   - **Build & install on 3DS:** open 3dsDL on the console first. Click **3DS not found** to set the address it shows, and choose **Allow** on the 3DS.
   - **Download .CIA:** copy it to the SD card and install it with any title manager.

<details>
<summary><strong>Command line</strong></summary>

```bash
./slot2 game.gba                          # build the .cia in this folder
./slot2 --install --host 3ds.local *.gba  # build, send and install
./slot2 --banner flat --night 1 game.gba  # options of the title
./slot2 --help                            # everything else
```

</details>

> [!TIP]
> **Rebuilding a game keeps its saves** as long as the *Save file name* stays the same. Saves, restore points and settings live in `sdmc:/mGBA/forwarders/`. The settings of the new build replace those changed on the console.

---

## Controls & Options

| Control | Action |
| --- | --- |
| **D-Pad / Circle Pad, A, B, L, R, START, SELECT** | Game controls |
| **X** or **Menu** | Pause menu |
| **ZR** | Fast forward: hold, toggle or off |
| **ZL** | Quick Save to the current slot *(asks before replacing)* or off |
| **C-Stick left / right** | Change slot, or off |
| **Touch** | Everything on the lower screen |

- **Screen:** Night Mode, size (Pixel perfect, Fit, Stretch), filter, ghosting, lower screen (Controls, Dimmed, Off).
- **Controls:** fast forward speed, ZR, ZL and C-Stick.

---

## Building from Source

```bash
# dkp-pacman (or pacman, on Arch)
sudo dkp-pacman -S 3ds-dev 3ds-zlib 3ds-libpng
git clone https://github.com/MBaliver/slot2.git && cd slot2
emulator/build.sh          # fetches mGBA, applies the patch, builds, fills injector/runtime
injector/slot2       # runs from the repository
tools/package.sh           # release files in dist/

tools/build-wasm.sh        # makerom and bannertool as WebAssembly (fetches Emscripten)
tools/build-site.sh        # the web version, in _site/
python3 -m http.server -d _site
node --test web/tests/core.test.mjs
```

Built with devkitARM r68, libctru 2.7.1 and citro3d 1.7.1. `makerom` and `bannertool` are downloaded and checked by `tools/fetch-3ds-tools.sh`.

### Repository Layout

- `injector/` — the app: ROM identification, artwork, banners, `.cia` building, 3dsDL client, web page and command line.
- `web/` — the web version: the same logic in JavaScript, and its tests.
- `emulator/` — the changes to mGBA as a patch, and the build script.
- `tools/` — 3DS tools download, packaging, web build, icons, screenshots and the Azahar driver.
- `docs/` — [how it works](docs/how-it-works.md), screenshots and the Sunset Sail demo.

---

## Reporting a Bug

Say which release you used, or that it was the web version and which browser, the CRC shown under *Saves*, the console model, and what happened. **Do not attach ROMs or `.cia` files.**

---

## About, Credits & License

- **Project:** [**MBaliver**](https://github.com/MBaliver).
- **Emulator and 3D console model:** [**mGBA**](https://mgba.io) by Jeffrey Pfau and contributors.
- **Data and artwork:** [libretro-database](https://github.com/libretro/libretro-database) and [libretro-thumbnails](https://github.com/libretro-thumbnails), downloaded when needed and not included here. The web version serves a reduced copy of the data (CC BY-SA 4.0).
- **Tools:** [makerom](https://github.com/3DSGuy/Project_CTR), [bannertool](https://github.com/Epicpkmn11/bannertool), [3dsDL](https://github.com/ankushKun/3dsDL) (used only through its Wi-Fi interface). Icons from [Lucide](https://lucide.dev), web font [Inter](https://rsms.me/inter).
- **Disclaimer:** Non-commercial fan project, not made, endorsed or supported by Nintendo. *Game Boy Advance* and *Nintendo 3DS* are trademarks of Nintendo. No games, saves or commercial artwork are included. Use backups of games you own.
- **License:** [MPL-2.0](LICENSE). The test driver `devcmd` is GPL-3.0, and so is the built emulator that contains it. Details in [THIRD_PARTY.md](THIRD_PARTY.md).

### AI Disclosure

Claude Opus 5.5 assisted in writing the injector, the web version, the touch screen UI and the documentation, under the direction and design decisions of MBaliver, with verification in Azahar.

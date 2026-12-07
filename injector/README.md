# Slot2

Turns a GBA backup into a `.cia` for New 3DS that runs on Slot2, an mGBA frontend: the ROM, its settings, an icon and a banner in one title that boots straight into the game.

    ./slot2                     open the app in the browser
    ./slot2 game.gba            build game.cia in the current folder
    ./slot2 --install game.gba  build, send and install through 3dsDL
    ./slot2 --help              titles, artwork, save type, game settings

Needs Python 3.11+, `ffmpeg` and `rsvg-convert`. After changing the emulator, run `emulator/build.sh`.

- Game data and artwork come from libretro-database and libretro-thumbnails, and are kept in `~/.cache/slot2`. ROMs never leave the computer, except to the 3DS.
- The 3DS address is kept in `~/.config/slot2/config.json`.
- Saves, restore points and changed settings stay on the SD card in `/mGBA/forwarders`, named after the save file name. Keep that name when rebuilding a game and it keeps its saves.
- Settings in a newly built `.cia` replace the ones changed on the console.

The default banner is 3D, with the game on the screen of mGBA's console model (MPL-2.0). `--banner flat` makes a plain picture instead.

## vc.ini (inside the .cia)

`stamp` identifies the build, `code` is the game code, `savetype` forces a save type. The rest are option indexes, listed by `--help`.

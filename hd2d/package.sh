#!/bin/sh
# Puts everything another player needs into release/. No game data goes in there: the ROM, zelda3_assets.dat, saved games
# and pictures of the game stay out, and the list of files is checked again at the end.
set -e
cd "$(dirname "$0")/.."
name="Zelda3-HD2D-$(uname -s | sed 's/Darwin/macOS/')-$(uname -m)"
out="release/$name"
make PYTHON="${PYTHON:-python3}" zelda3 >/dev/null
[ -e "$out" ] && { echo "$out exists already. Move it away first."; exit 1; }
mkdir -p "$out/hd2d" "$out/assets" "$out/other" "$out/saves" "$out/msu"
cp zelda3 "$out/"
sed -e '/^## Before and after/,/^<\/details>/d' -e '/#before-and-after/d' -e '/<img src="docs/d' README.md > "$out/README.md"  # without the pictures of the game
cp hd2d/README.md "$out/LIESMICH.md"  # the short German guide
cp zelda3.ini LICENSE.txt requirements.txt "$out/"
cp hd2d/prepare.py "$out/hd2d/"
cp assets/*.py assets/palette_usage.bin assets/music_info.yaml "$out/assets/"  # the last two are lists made by the people of zelda3
cp other/3x5_font.png "$out/other/"
if [ "$(uname -s)" = Darwin ]; then  # SDL has to come along
  lib=$(otool -L zelda3 | awk '/libSDL2/ {print $1; exit}')
  cp "$lib" "$out/libSDL2-2.0.0.dylib"
  install_name_tool -change "$lib" @executable_path/libSDL2-2.0.0.dylib "$out/zelda3" 2>/dev/null
  install_name_tool -id @executable_path/libSDL2-2.0.0.dylib "$out/libSDL2-2.0.0.dylib" 2>/dev/null
  codesign -f -s - "$out/libSDL2-2.0.0.dylib" 2>/dev/null
  case "$lib" in *sdl2-compat*)  # the SDL 2 of Homebrew is a thin layer over SDL 3
    cp "${lib%/sdl2-compat/*}/sdl3/lib/libSDL3.0.dylib" "$out/libSDL3.dylib"  # the name it is looked for
    codesign -f -s - "$out/libSDL3.dylib" 2>/dev/null;;
  esac
  codesign -f -s - "$out/zelda3" 2>/dev/null
fi
if command -v pyinstaller >/dev/null; then  # then nobody needs Python
  pyinstaller --noconfirm --distpath "$out" --workpath release/work --specpath release/work --name prepare \
    --hidden-import PIL.Image --hidden-import yaml --collect-submodules PIL --collect-submodules yaml hd2d/prepare.py >/dev/null 2>&1 || echo "PyInstaller failed, Python is needed on the other computer."
else
  echo "Without PyInstaller the other computer needs Python 3 for the first start."
fi
bad=$(find "$out" -type f \( -iname '*.sfc' -o -iname '*.smc' -o -name '*.dat' -o -name '*.sav' -o -name '*.bps' -o -name '*.ppm' -o -name "*.yaml" ! -name music_info.yaml -o -name '*.pcm' -o -name '*.txt' ! -name LICENSE.txt ! -name requirements.txt \) -not -path "$out/prepare/*")
[ -z "$bad" ] || { echo "GAME DATA IN THE PACKAGE:"; echo "$bad"; exit 1; }
echo "$out"

#!/usr/bin/env bash
# Copy a finished build (build.sh) into the MO2 mod "Assault". Close the game first, then tick the
# mod (and its plugin) in MO2. Environment overrides: ASSAULT_BUILD, MO2
set -euo pipefail
SRC="${ASSAULT_BUILD:-$HOME/Games/assault-build}/Assault"
MO2="${MO2:-$HOME/Games/mo2-lint/mo2-fallout4-steam}"
[ -f "$SRC/Assault.esp" ] || { echo "nothing built in $SRC" >&2; exit 1; }
HOST=()
[ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
if "${HOST[@]}" pgrep -f 'Fallout4\.ex[e]' > /dev/null; then
	echo "Fallout 4 is running; close it first" >&2
	exit 1
fi
mkdir -p "$MO2/mods/Assault"
# a clean install of our own folders and plugin (meta.ini stays), so files the build no longer makes do not linger in the game
rm -rf "$MO2/mods/Assault/Meshes" "$MO2/mods/Assault/Materials" "$MO2/mods/Assault/Textures" "$MO2/mods/Assault/Assault.esp"
cp -r "$SRC/." "$MO2/mods/Assault/"
diff -r -x meta.ini "$SRC" "$MO2/mods/Assault"
echo "installed $MO2/mods/Assault"

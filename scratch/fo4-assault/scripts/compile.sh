#!/usr/bin/env bash
# Compile this project's Papyrus (papyrus/) with the Creation Kit's compiler under Proton's Wine (the method of fo4-pax build/compile.sh, Alexandria fo4-deck-mo2-setup).
# Usage: scripts/compile.sh Assault:RiderLog   -> ~/Games/papyrus/out/Assault/RiderLog.pex
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
PROTON="${PROTON:-$HOME/.local/share/Steam/steamapps/common/Proton 11.0}"
HOME_DIR="${PAPYRUS_HOME:-$HOME/Games/papyrus}"
BASE="$HOME_DIR/base"; OUT="$HOME_DIR/out"
mkdir -p "$HOME_DIR/prefix" "$OUT"
win() { printf 'Z:%s' "${1//\//\\}"; }
HOST=(); [ -f /.flatpak-info ] && HOST=(flatpak-spawn --host)
failed=0
for name in "$@"; do
	pex="$OUT/${name//://}.pex"; rm -f "$pex"
	"${HOST[@]}" env WINEPREFIX="$HOME_DIR/prefix" WINEDEBUG=-all "$PROTON/files/bin/wine" "$FO4/Papyrus Compiler/PapyrusCompiler.exe" "$name" \
		-f="Institute_Papyrus_Flags.flg" -i="$(win "$REPO/papyrus");$(win "$BASE")" -o="$(win "$OUT")" || true
	if [ -f "$pex" ]; then echo "OK   $pex"; else echo "FAIL $name"; failed=1; fi
done
exit $failed

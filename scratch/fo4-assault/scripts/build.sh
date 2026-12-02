#!/usr/bin/env bash
# Build FO4-Assault from the installed game: models and plugin, laid out as an MO2 mod.
# Everything built is game-derived and goes outside git (default ~/Games/assault-build).
# Needs: Fallout 4 with Automatron and Far Harbor, and baunpack (Rhodes scripts/fo76utils/build-baunpack.sh).
# Usage: build.sh [tier]        Environment overrides: FO4, BAUNPACK, ASSAULT_BUILD
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
OUT="${ASSAULT_BUILD:-$HOME/Games/assault-build}"
TIER="${1:-10}"
EXTRACT="$OUT/extracted"
MOD="$OUT/Assault"
rm -rf "${EXTRACT:?}" "${MOD:?}"
mkdir -p "$EXTRACT/robot" "$EXTRACT/wet" "$EXTRACT/head" "$EXTRACT/combat" "$MOD/Meshes/Assault/Armor"
(cd "$EXTRACT/robot" && "$BAUNPACK" "$FO4/Data/DLCRobot - Main.ba2" -- assaultronconstruction >/dev/null)
(cd "$EXTRACT/wet" && "$BAUNPACK" "$FO4/Data/DLCCoast - Main.ba2" -- dlc03/armor/combatunderarmor/foutfit.nif >/dev/null)
(cd "$EXTRACT/head" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- characterassets/basefemalehead.nif >/dev/null)
# The combat armor plates: the sturdy ("mid") arms, thigh plates and chest, and the palette that colours them.
(cd "$EXTRACT/combat" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- \
	armor/combatarmor/f_arm_mid_l.nif armor/combatarmor/f_arm_r.nif armor/combatarmor/f_leg_mid_l.nif \
	armor/combatarmor/f_leg_mid_r.nif armor/combatarmor/f_torso_mid.nif >/dev/null)
(cd "$EXTRACT/combat" && "$BAUNPACK" "$FO4/Data/Fallout4 - Materials.ba2" -- \
	materials/armor/combat/combatarmor_arm.bgsm materials/armor/combat/combatarmor_leg.bgsm \
	materials/armor/combat/combatarmor_torso.bgsm >/dev/null)
for n in 1 2 3 4 5 6 7 8 9; do
	(cd "$EXTRACT/combat" && "$BAUNPACK" "$FO4/Data/Fallout4 - Textures$n.ba2" -- textures/armor/combatarmor/combatarmor_palette_d >/dev/null)
done
python3 -I "$HERE/makeshadow.py" "$EXTRACT/combat" "$MOD"
python3 -I "$HERE/writeframe.py" \
	"$EXTRACT/robot/meshes/actors/dlc01/robot/parts/assaultron" \
	"$EXTRACT/wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif" \
	"$EXTRACT/head/meshes/actors/character/characterassets/basefemalehead.nif" \
	"$MOD/Meshes/Assault/Armor" "$EXTRACT/combat/meshes/armor/combatarmor" --tier "$TIER"
python3 -I "$HERE/buildplugin.py" "$MOD/Assault.esp"
echo "built $MOD"

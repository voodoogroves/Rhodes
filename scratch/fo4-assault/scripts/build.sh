#!/usr/bin/env bash
# Build FO4-Assault from the installed game: models and plugin, laid out as an MO2 mod.
# Everything built is game-derived and goes outside git (default ~/Games/assault-build).
# Needs: Fallout 4 with Automatron and Far Harbor, and baunpack (Rhodes scripts/fo76utils/build-baunpack.sh).
# Environment overrides: FO4, BAUNPACK, ASSAULT_BUILD
#
# Two frames on the Assaultron's own body (cleaned up 2026-12-03): Assault Frame - Stealth (the robot body with its factory plates bound in) and
# Assault Frame - Hydraulic (the Automatron Hydraulic frame on the same body). The earlier experiments (the human-body Hydraulic suit, the stealth legs,
# the A/B and arm-turn tests) are no longer built; their scripts stay in this folder (writeframe.py and fitlib.py are still libraries).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
FO4="${FO4:-$HOME/.local/share/Steam/steamapps/common/Fallout 4}"
BAUNPACK="${BAUNPACK:-$HOME/.local/bin/baunpack}"
OUT="${ASSAULT_BUILD:-$HOME/Games/assault-build}"
EXTRACT="$OUT/extracted"
MOD="$OUT/Assault"
# Clean only what this script recreates: the extracted folder also holds the Warmonger and stealth-dominator study meshes.
rm -rf "$EXTRACT/robot" "$EXTRACT/wet" "${MOD:?}"
mkdir -p "$EXTRACT/robot" "$EXTRACT/wet" "$EXTRACT/stealth-dominator" "$MOD/Meshes/Assault/Armor"
# The Hydraulic frame parts, and the Marine wetsuit (the container model and the body's skin, neck and forearms).
(cd "$EXTRACT/robot" && "$BAUNPACK" "$FO4/Data/DLCRobot - Main.ba2" -- assaultronconstruction >/dev/null)
(cd "$EXTRACT/wet" && "$BAUNPACK" "$FO4/Data/DLCCoast - Main.ba2" -- dlc03/armor/combatunderarmor/foutfit.nif >/dev/null)
# The robot's own body parts and the factory armor plates.
(cd "$EXTRACT/stealth-dominator" && "$BAUNPACK" "$FO4/Data/DLCRobot - Main.ba2" -- dlc01_legsassaultron dlc01_torsoassaultron dlc01_armleftassaultron dlc01_armrightassaultron legleftarmorassaultronupper legrightarmorassaultronupper >/dev/null)
(cd "$EXTRACT/stealth-dominator" && "$BAUNPACK" "$FO4/Data/Fallout4 - Meshes.ba2" -- actors/robot/parts/legleftarmorassaultronlow actors/robot/parts/legrightarmorassaultronlow actors/robot/parts/frontarmorassaultron actors/robot/parts/reararmorassaultron actors/robot/parts/armleftassaultronarmor actors/robot/parts/armrightassaultronarmor >/dev/null)
python3 -I "$HERE/writebody.py" "$EXTRACT" "$MOD/Meshes/Assault/Armor"
python3 -I "$HERE/writehydra.py" "$EXTRACT" "$MOD/Meshes/Assault/Armor"
python3 -I "$HERE/buildplugin.py" "$MOD/Assault.esp"
echo "built $MOD"

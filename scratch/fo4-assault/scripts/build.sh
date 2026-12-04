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
# the Wasteland plate tiers (the rough frames), in their own folder
rm -rf "${EXTRACT:?}/wasteland-all"; mkdir -p "$EXTRACT/wasteland-all"
(cd "$EXTRACT/wasteland-all" && "$BAUNPACK" "$FO4/Data/DLCRobot - Main.ba2" -- assaultronwasteland >/dev/null)
python3 -I "$HERE/writebody.py" "$EXTRACT" "$MOD/Meshes/Assault/Armor"
python3 -I "$HERE/writehydra.py" "$EXTRACT" "$MOD/Meshes/Assault/Armor"
python3 -I "$HERE/writehydra.py" "$EXTRACT" "$MOD/Meshes/Assault/Armor" 01
python3 -I "$HERE/writehydra.py" "$EXTRACT" "$MOD/Meshes/Assault/Armor" 09
for T in w10 w09 w01 kdevil kraider kgorgon kfury; do python3 -I "$HERE/writehydra.py" "$EXTRACT" "$MOD/Meshes/Assault/Armor" $T; done
# vanilla names and descriptions for the cloned lining mods (the plugin reads them at build time)
(cd "$EXTRACT" && "$BAUNPACK" "$FO4/Data/Fallout4 - Interface.ba2" -- strings/fallout4_en >/dev/null)
ASSAULT_BUILD="$OUT" python3 -I "$HERE/buildplugin.py" "$MOD/Assault.esp"
# the forearm armor's recoloured material and texture (the metal armor's, matched to the plating's colour) (the heavy forearm's spike and clasps use it)
mkdir -p "$EXTRACT/matcmp" "$EXTRACT/texcmp"
(cd "$EXTRACT/matcmp" && "$BAUNPACK" "$FO4/Data/Fallout4 - Materials.ba2" -- materials/armor/metal/metalarmor1 >/dev/null)
for A in "$FO4/Data/Fallout4 - Textures"*.ba2; do (cd "$EXTRACT/texcmp" && "$BAUNPACK" "$A" -- armor/metal/metalarmor1_d actors/sentrybot/wastelandrobotkit_d >/dev/null); done
python3 -I "$HERE/makeforearm.py" "$EXTRACT" "$MOD"
# the test logger script (compiled beforehand with scripts/compile.sh Assault:RiderLog; skipped when absent)
PEX="$HOME/Games/papyrus/out/Assault/RiderLog.pex"
if [ -f "$PEX" ]; then mkdir -p "$MOD/Scripts/Assault" && cp "$PEX" "$MOD/Scripts/Assault/RiderLog.pex"; fi
# the frame's ground and workbench model (a static copy of the chassis and plates in the shell of the wetsuit's own ground model)
mkdir -p "$EXTRACT/coast" && (cd "$EXTRACT/coast" && "$BAUNPACK" "$FO4/Data/DLCCoast - Main.ba2" -- dlc03/armor/combatunderarmor/outfitgo.nif >/dev/null)
python3 -I "$HERE/make_ground.py" "$MOD" "$EXTRACT/coast/meshes/dlc03/armor/combatunderarmor/outfitgo.nif"
# first-person arm models without the Voltaic hose and the Warmonger shoulder plates
python3 -I "$HERE/make1st.py" "$MOD"
echo "built $MOD"

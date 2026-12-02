# Handoff: fo4-assault
Updated: 2026-12-02 (night), from VS Code on Steam Deck

Working name **FO4-Assault** (owner's pick). Lives in Rhodes `scratch/` until the owner makes it a repo.

## State

**The visuals are done-enough (owner, 2026-12-02).** About twenty rounds of build, in-game look and fix. The suit loads and wears with no crash. Owner's last look: "looks good!"

**What it is:** Assaultron-styled armor for a person, as normal armor pieces over any underarmor, vanilla female body. Not power armor (the Assaultron is a robot with no frame; nothing like it exists as a human-sized suit). The look is an exosuit: the Automatron **Hydraulic** robot frame (exposed pistons, hoses, motor discs, braces; `DLCRobot - Main.ba2`, `assaultronconstruction<part>armor_10.nif`) laid along the body, with vanilla sturdy combat armor plates under it, in the frame's own worn yellow. Hands and gloves out of scope. Frame tiers considered: `_01` Actuated (flat braces; too sparse alone), `_09` Voltaic (busiest; crowds the left elbow), `_10` Hydraulic (chosen).

**Prior art** (downloaded to `~/Downloads`, personal use only; each author's permission needed to build on or release): Graf's Assaultron Armor, Assaultron Costume, Assaultroness, Assaultron CBBE. Not used in the build.

## Build and install

`scripts/build.sh [tier]` then `scripts/install-mo2.sh` (game closed) make and install the MO2 mod **Assault** (`Assault.esp`, an ESL-flagged plugin with Fallout4.esm as its only master, six models, three palettes, five materials) from the installed game (needs Automatron and Far Harbor; `baunpack`; `ffmpeg` is not needed). Everything built goes to `~/Games/assault-build/` and everything extracted from the game stays out of git (Rhodes `docs/decisions.md`, 2026-11-24).

| Script | Does |
|---|---|
| `writeframe.py` | writes the six models: each is the Marine wetsuit's outfit (`dlc03/armor/combatunderarmor/foutfit.nif`, head: `basefemalehead.nif`) with every block kept byte for byte except its shapes, shader and textures; adds the frame shape, then the combat plate shapes |
| `fitlib.py` | the placement of robot parts on the body (legs, arms, chest, back unit, head, feet, ring helpers) |
| `makeshadow.py` | the palettes and materials that colour the combat plates |
| `buildplugin.py` | `Assault.esp`: six ARMO and ARMA records, stats and keywords read from the vanilla combat pieces at build time |
| `poke.py` | fault finding: does the suit poke through the outer side plate |

`writeframe.py` flags for fault finding: `--leg-clear`, `--no-outer-fix`, `--no-winding`. It stops the build if a shape uses a bone number past its own bone list, and reads every model back.

## The six pieces

| Piece | ARMO | Addon | Slot |
|---|---|---|---|
| Chest | `01000810` | `01000800` | 41 |
| Left arm | `01000811` | `01000801` | 42 |
| Right arm | `01000812` | `01000802` | 43 |
| Left leg | `01000813` | `01000803` | 44 |
| Right leg | `01000814` | `01000804` | 45 |
| Head frame | `01000815` | `01000805` | 54 (the slot a hat took without hiding hair) |

IDs are fixed and never reused (next free ARMO `0x01000816`, addon `0x01000806`). In game: `help "Assault Hydraulic" 4 ARMO`. Women's models only.

**Stats (owner's call):** base values from the vanilla combat piece plus a small frame bonus (chest 15 to 19, arms 9 to 11, legs 8 to 10, head 6; energy equals physical); a built-in radiation resistance (chest 5, limbs 3, head 2: about a third of a vanilla radiation lining, "Brotherhood-style", black and no logo); keywords and the lining, size and legendary mod slots copied from the combat piece; the material tier and paint slots left off (they would swap the model or colour). No object template or naming rules, so whether the workbench offers the mod slots is **not yet checked**.

## What the suit is

- **Frame** (robot kit yellow): hip motor discs, thigh hoses and rails, knee swivels, shin braces, foot shells, shoulder discs, a back power pack, and a head frame (open square, no faceplate, widened to take a head; motor and tank behind it, joined by a connector and hose).
- **Plates** (vanilla sturdy combat armor, `armor/combatarmor/f_*_mid`): arms whole (left forearm left for the Pip-Boy), the chest vest in black with yellow plates, yellow metal straps and belt, a belt of pouches (black fabric, the game's own snaps and caps), the groin plate and its straps. No combat thigh plates (tried, dropped). The yellow comes from palettes (the combat diffuse is a grey mask and the grey picks the palette column): plates and straps in a rust-to-yellow ramp with mottling, the vest and pouches graphite.
- **Legs:** the frame's own flat front plate and raised side plates; the raised outer side plate cut finer and fitted to the suit's true surface so the thigh no longer pokes through; a worn strap across the back of the lower thigh (z -78) joining the side plates; the knee swivel moved out with its brackets pulled to meet it; feet fitted to the boot (shifted, turned 19 degrees, sized with a margin). The copied front thigh plate (`front_copy()`) is off; its code stays.

## Method notes worth keeping (not yet in Alexandria)

- A skinned shape can be fitted onto the player by moving every vertex with a placement function and carrying normals and tangents with its numerical slope; keep bone weights by mapping each robot bone to its human twin.
- A fit can **fold** triangles; the game draws one side only, so folded ones are holes. Turn any triangle whose winding disagrees with its normals.
- A flat polygon with few corners cuts through a bulge between them: cut it finer (`subdivide`) and fit every point to the suit's real surface (ray test against its triangles), moving both faces together to keep thickness.
- A model with two shapes (a decal first) has two skin instances: take the shape's own, not the first.
- Small 1 to 2 triangle parts are decals (bolts, vents); buried in their host they show as black marks. Raise them onto the host.
- The combat armor's palette is 128 wide x 64 tall; the diffuse grey picks the column. Measure each part's grey under its UVs to see which palette band it uses.
- Check geometry by measuring, not by eye: the black diamond, the swivel and the feet were each found that way.

## Not done

First-person arm models (the arm items show the third-person model in first person); male models; recipes and a way to find the pieces in the world (console only so far); our own ground model (all use the vanilla combat chest); the workbench mod slots unchecked; minor capabilities for the frame (owner idea); a black or other paint option for the frame; the Voltaic and Actuated tiers; the light suit (owner: stealth suit with Graf-style plates over it, shelved).

## Open questions

- Release: shipping reshaped vanilla meshes and recoloured textures is the accepted risk from the PAX decision; Graf's and other authors' pieces would need permission (none are used).
- Light or medium armor underneath for protection: decide from play.
- Head: our open frame is in; the vanilla Assaultron helmet and the CBBE skull head were not tried.
- Graduate to a repo (`fo4-assault`): when the owner says.

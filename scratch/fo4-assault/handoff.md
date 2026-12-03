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

## The suit (one item) and the head frame

**One suit (owner, 2026-12-02):** a single full-body armor record like the Mechanist outfit: **`Assault Frame - Hydraulic`**, ARMO `03000810`, head frame included. Eight addons: our five (chest `03000800`, arms `03000801`/`02`, legs `03000803`/`04`), the head frame `03000805` (slot 54, leaves the hair) and Far Harbor's Marine wetsuit body and gloves (`0103A553`, `0103A554`), so it needs no underarmor (slots 33 to 45 and 54). Three masters (Fallout4.esm, DLCCoast.esm, DLCRobot.esm), so our IDs start `03` (the console IDs `fe...` do not change). The old piece ARMOs `03000811` to `03000815` stay as **non-playable** records (saves may hold them); never reuse IDs (next free ARMO `0x03000816`, addon `0x03000806`, other records from `0x03000826`). In game: `help "Assault Frame" 4 ARMO`. **Scope (owner, 2026-12-02): female body shape only for now** (the vanilla female body; no male models, no other body shapes; the male model slot of each addon points at the same female model).

**Stats (owner, 2026-12-02):** damage 225, energy 225, radiation 75 for the whole suit (wetsuit with ballistic weave +150 under sturdy combat armor in BOS paint, as the upper limit). No weave keyword and no tier or paint slot: not weave-able. The lining, size and legendary mod slots are kept from the chest piece (workbench behaviour **not checked**).

**Recipe (owner, 2026-12-02):** COBJ `03000825`, built at the **chemistry station** (category Utility): six Hydraulic parts (head, chest, two arms, two legs: 8 steel, 8 rubber, 8 ceramic, 4 adhesive each) plus the scrap of a sturdy combat set (28 steel, 28 leather, 24 cloth, 12 adhesive): steel 76, rubber 48, ceramic 48, adhesive 36, leather 28, cloth 24. Locked as vanilla locks the Hydraulic parts: the global `co_DLC01Bot_Torso_Assaultron_Armor_Construction_Global` (set by the finale quest `DLC01MQ05`) and the Armorer rank 4 perk (`Armorer03`). The wetsuit's scrap is not included (not found). **Recipe not yet checked in game.**

**Built-in capabilities (checked in game 2026-12-02: STR +2, END +2, falling 100, limb 60, jump 2.5 all show; a suit made before the fix kept no effects: add a fresh copy)** (one default mod `AssaultHydraulicSystems` `03000824`, attach point `03000820`, in the suit's default object template, modelled on the Captain Cosmos Space Suit): Strength +2 and Endurance +2 (2x Fortifying); falling damage +100 with ENCH `03000823` (2x Acrobat's); jump height +2.5 via our own MGEF `03000821` and ENCH `03000822` (the Moon Boots' top level); Strengthened x3 (limb damage +60), Weighted x1, Dense x1 (vanilla enchantments, keywords and actor values). What jump 2.5 means in height is not measured.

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

First-person arm models (the arm items show the third-person model in first person); male models (out of scope for now); a way to find the pieces in the world (the recipe works; no world placement); our own ground model (all use the vanilla combat chest); the workbench mod slots unchecked; minor capabilities for the frame (owner idea); a black or other paint option for the frame; the Voltaic and Actuated tiers; the light suit (owner: stealth suit with Graf-style plates over it, shelved).

## Next (owner, 2026-12-02; for another session)

1. The **Voltaic** frame (tier `_09`; busiest, crowds the left elbow).
2. A **slimmer body armor set**: the same idea as Graf's, but **our own**, not built on it (owner: Graf's is not quite enough). Graf's stays prior art only.
3. Look at the **other Assaultron armor models**: the head helms (Gorgon, Hag, Succubus and the like, from the Assaultron head armor mods; Gorgon needs Armorer 3 and boosts the head laser) as head options.
4. **Colour and paint options** for the Hydraulic (white, black, olive, blue, red, green and so on): palettes in `makeshadow.py`; the frame's own colour and the plates' palette both need variants; the vanilla paint slot (`ap_armor_Paint`) was left off the suit.
Also waiting: the owner's mannequin pictures to check fit and clipping on the whole suit.

## Open questions

- Release: shipping reshaped vanilla meshes and recoloured textures is the accepted risk from the PAX decision; Graf's and other authors' pieces would need permission (none are used).
- Light or medium armor underneath for protection: decide from play.
- Head: our open frame is in; the vanilla Assaultron helmet and the CBBE skull head were not tried.
- Graduate to a repo (`fo4-assault`): when the owner says.

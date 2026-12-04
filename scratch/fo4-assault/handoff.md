# Handoff: fo4-assault

Updated: 2026-12-04 (morning), from VS Code on Steam Deck. Rewritten whole at the end of a long session, then **Voltaic added** (see its row and the effect-item notes below). The previous handoff is in git history and in `~/Games/assault-build/snapshots/baseline-20261203/handoff.md`; the whole state of this session (mod, scripts, this file) is in `~/Games/assault-build/snapshots/frames-20261204/`.

Working name **FO4-Assault**. Repo: `~/Repos/fo4-assault-frame` (README only; the scripts still live here in `scratch/fo4-assault/scripts/` until the owner says to move them). Never commit game assets (`docs/decisions.md`, 2026-11-24); only the owner commits.

## What it is

**Assaultron frames worn as underarmor, on the Assaultron's own metal body** (the game's robot torso, legs and arms replace the player's body; the player's head, wetsuit neck collar, forearm sleeves and gloves stay). Each *frame* is one armor record bundling the body and its plating (slots 33 to 45), so nothing layers on it. Vanilla female body only. Every frame carries the **Paint** slot (18 free robot-workbench colours).

**Eleven frames in the plugin, all installed and seen in game.** **Console ids are not the file ids below**: the plugin is light, so the console id is `FE` + the plugin's load-order number (three digits, e.g. `070a`; it changes) + **the last three digits of the file id**. Get it with `help "Assault Frame - Voltaic" 4 ARMO` (or `help "Assault Frame" 4 ARMO`), then `player.additem <id> 1`. Give the owner the last three digits, never the `03...` form:

| Frame | ARMO | What it is | Owner's verdict |
|---|---|---|---|
| Stealth | `03000818` | robot body + factory Assaultron plates (71/71/22) | built earlier |
| Hydraulic | `03000850` | Automatron Hydraulic frame (225/225/75, built-in systems, recipe) | built earlier |
| Actuated | `03000870` | Automatron `_01`: lean back pack, shoulder pads, leg panels | **good: small, no clipping, moves well** |
| Warmonger | `03000880` | Wasteland tier 10: spikes, wide back drum, long wrapped legs | legs great, chest workable, shoulders close in; **back is large**; "love it" |
| Merciless | `03000890` | Wasteland tier 09 | technically good; **front, back and shoulders stick out too far on a person**; may not ship; its big plates may suit a power armor frame |
| Primal | `030008A0` | Wasteland tier 01: flat shield plates, leg cages | technically good, smaller, legs lightly armored; fit on a human unsure; **its forearm look is the winner** |
| Devil | `030008B0` | Rust Devil kit (front 04, arms 01 and 04, legs 02 and 05) with Primal's rear (01) | good; front and back stick out a bit |
| Raider | `030008C0` | symmetric mix: front 05, rear 04, arms 02, legs 06 | good; front and back stick out a bit |
| Gorgon | `030008D0` | the real Gorgon kit: front 09, rear 08 (wide spiked fan), arms 10 and 09, legs 10 | legs and right arm loved |
| **Voltaic** | `03000900` | Automatron `_09`: coils, discs, a large back unit with hose loops, **plus its animated electric glow** (effect shapes copied from the game's part) | **"they look fantastic"** (yellow, glow arcs seen on the hoses and shoulder); placeholder stats 600 / 30 / 140 / 40, no recipe |
| **Fury** | `030008E0` | the owner's mash-up: front 04, rear 08 pulled to half depth, arms 09 plus the Raider's shoulder cap (tier 02, 85%), Gorgon legs | **"I really like this one"** |

Owner: "all of these look good and move good, but I'm not sure we'd use any of them; we may include them for completeness." Naming rule `Assault Frame - <Name>`. **Stats on every new frame are placeholders** (rough frames 400 / 28 / 100 / 30, no recipe; Actuated 500 / 26 / 120 / 35 with a vanilla-cost recipe). Owner, 2026-12-03: "don't worry about recipe, ingredients or values / abilities yet, just the looks."

The Wasteland frames are mix-and-match: the Rust Devils are patchworks, not tier sets (Alexandria `fo4-parts-index`: Devil, Demon, Succubus, Hag, Gorgon kits). **Ignore the helms** (owner), "but they are nice to ground the name".

## The right forearm piece (all seven rough frames: Warmonger to Fury)

Owner asked for a metal cuff on the right forearm of the rough frames only (not Actuated, Voltaic, Hydraulic). Settled after five tries:
- **Higher-end frames (Warmonger, Merciless, Gorgon, Fury): the vanilla heavy metal armor right forearm** (`armor/metal/farmr_heavy_1`, extracted to `~/Games/assault-build/extracted/metalarm/`); **lower-end (Primal, Devil, Raider): the light one**. The elbow piece is left out (parts whose middle is not 2 units past the elbow along the forearm axis); mid is the same forearm as light.
- **Base plate: the frame's own material (so it takes paint), UVs wrapped round the forearm from the middle of the flattest large UV island of Warmonger's back drum** (30 triangles, centre u 0.581 v 0.778, 0.0056 texels per unit: the plating's own, soft, density). `FOREARM_LOOK = "barrel"`.
- **Heavy forearm's spike and its four clasps** (loose parts 7, 9, 28 and 17, 18, 19, 20 of the heavy mesh) keep the vanilla UVs and use a **recoloured, less saturated copy of the metal armor texture** (`makeforearm.py`; `SPIKE_LOOK = "recolour"`, `SATURATION = 0.5`; the spike does not take paint). Owner: "they look good".
- Tried and shelved (kept behind switches): a generated smooth ring (`makecuff.py`: too smooth, plain), the Raider arm piece shrunk onto the forearm (`forearm_plate`, scoop-shaped), the frame's material with UVs projected from one triangle (`FOREARM_LOOK = "frame"`: streaky, because the patch spilled past its UV island).

## Build and install

```
cd ~/Repos/Rhodes/scratch/fo4-assault/scripts
bash build.sh            # extracts from the installed game, writes models, plugin, forearm material and texture to ~/Games/assault-build/Assault (a few minutes)
bash install-mo2.sh      # game CLOSED: clean install into MO2's mod "Assault" (Meshes, Materials, Textures, Assault.esp); refuses if Fallout4.exe runs
```
- One build at a time, `ulimit -v 6000000`, a `timeout` (there is now also `scripts/run-build.sh` in Rhodes for this). Long builds: run in the background and wait for the notification.
- **Install ritual:** the owner says "game is closed, go ahead and install". Check `flatpak-spawn --host pgrep -f 'Fallout4\.ex[e]'`, copy `mods/Assault` to `~/Games/assault-build/backup-installed-<time>/`, run the installer (it `diff`s the result), report the count of model files (51 now). Never install without that go-ahead. They unequip and re-equip to refresh models.
- Needs Automatron and Far Harbor (Nuka-World was only looked at: the Disciples arms were a candidate, never used). Loose files need the Test profile's `fallout4custom.ini` (`bInvalidateOlderFiles=1`, empty `sResourceDataDirsFinal=`): set.
- Pictures go in `~/Downloads/assault-frames/` (renders: `rough_*`, `catalog_*`, `kit_*`, `fury.png`, `spike_parts.png`, `chain_parts.png`, `cand_*`...). Game-derived: never commit.

## Scripts (`scratch/fo4-assault/scripts/`)

**Run by `build.sh`:** `writebody.py` (body, plates, sleeves, collar, arm fit; `arm_fit` now also returns the shoulder joint `Hs`), `writehydra.py` (all the frame parts, see below), `buildplugin.py` (the plugin), `makeforearm.py` (the recoloured forearm material and texture).
**`writehydra.py TIER`:** `10`/`09`/`01` = Automatron Hydraulic/Voltaic/Actuated parts; `w10 w09 w05 w01` = Wasteland plate frames; `kdevil kraider kgorgon kfury ksuccubus kdevil03` = kits (`KITS`: a tier per slot, from the Rust Devils' templates; `EXTRA`/`EXTRA_SCALE` add a part from another tier, scaled about the shoulder joint; `REAR_SQUASH` pulls the rear plate's depth in about the torso's back edge, `REAR_EDGE = -7`). Writes five models per frame (chest, two arms, two legs); a slot a tier lacks is skipped, never written empty. The right-arm model also gets the forearm piece (`CUFF_BY_KIT`, `metal_forearm`, `barrel_look`, `SPIKE_PARTS`).
**New libraries/tools this session:** `makecuff.py` (generated ring, shelved), `makeforearm.py`, `renderframe.py` (a build folder's models on the chassis), `renderpart.py` (any model on the chassis), `rendertiers.py`, `rendercatalog.py`, `renderfront.py`, `measurecatalog.py` (placed size of every Wasteland plate option per slot).
**Changed:** `writeframe.py` (`build_geometry(sources, skin_index, shape_nth, only_nth)` builds one shape of a multi-shape part; `plate_item(..., prefix)` takes a shape-name prefix; `write_piece` honours `item["no_colour"]`), `buildplugin.py` (`frame_records`, `rough_records`, `ROUGH` table; next free ids from `030008F0`).
Unchanged from the earlier handoff: `hydraplace.py`, `cpoints.py`, `fitlib.py`, `writelegs.py`, `fitshin.py`, `wrapmock.py`, `posesim.py`, `mockup_warmonger.py`, `fitlegs.py`; history: `makeshadow.py`, `makeblack.py`, `armturn.py`, `poke.py`.

## How it is made (additions to the earlier handoff; the rest is in Alexandria `fo4-fitting-to-the-player`, `fo4-parts-index`)

- **The shared-bone method (`hydraplace.py`) places every Wasteland and construction part.** A plain body shift is only right for some (Warmonger's front and rear; the arms and legs); the front and rear of tiers 05, 08 and 09 end at the feet or far out without it.
- **Voltaic (`_09`) parts have two shapes**: an animated emissive effect shape (the electric glow: `BSEffectShaderProperty` `TeslaTileScroll.BGEM`, two UV-scroll controllers with interpolators and data, an alpha property) and a normal lit one. `write_piece` now takes an **"effect" item** (`effect_blocks` in `writeframe.py`): the shape, the container's skin, then the source's shader, controller chain, interpolators, data and alpha property copied verbatim with every reference renumbered; block positions are now cumulative (an item no longer has a fixed five blocks), and the first item must still be the lit frame. `writehydra.py` emits them for any part with an effect shape (`GLOW = True`). **Verified in game 2026-12-04: the glow animates.**
- **Vanilla player armor needs no fitting**: it shares the wetsuit's skin space and bones, so `plate_item` copies its vertex bytes and weights onto the container (metal armor shapes are named `FArmR_...`, hence the prefix).
- **Measured plate sizes** (placed, depth y, behind negative): torso depth is about 12 each side. Compact options: front 01 (19 deep), 03 (22), 04 (23); rear 01 (14 deep), 04 (22, only 26 wide), 03 (24); arms 02, 01, 04, 05 (about 20 wide); legs 01, 02, 05. Big: rear 05/07/09 (34 deep), rear 08 (a 110 wide fan, 42 deep), front 09 (35), arms 03/06/08/10 (30+ wide), legs 09/10 (fins 29 behind). Warmonger, Merciless and Sinister share near-identical legs.

## Decisions made with the owner this session (2026-12-03/04)

- Three Automatron tiers are not three frames: only silhouettes that read as different are built. Stealth, Actuated, Hydraulic done; **Voltaic done, with its glow** (2026-12-04; the owner definitely wanted it).
- Rough set = Warmonger (top), Merciless (middle), Primal (low) first, then more from unseen pieces (Devil with Primal's back, Raider), the Gorgon (to see the fan back), and **Fury**, the owner's mash-up of the parts they like.
- Fury changes asked for: Gorgon legs, Merciless arm on both sides, a closer front with flair (front 04 chosen), the rear plate's brace shortened and pulled forward (0.5 depth), the Raider's shoulder cap on top of the arms (shrunk 15%), a right-forearm cuff.
- **Power armor idea:** the big shoulder/arm plates (Merciless, Primal) could fit a power armor frame; PAX's first release is fixed at two sets (`docs/decisions.md`), so this waits for a later release. Not logged.
- Wanted later (owner, "at some point"): **Unarmored** (the base model with no plates) and **Nukatron** (needs a different, white suit or texture for the hands and neck collar than the wetsuit).
- The Rust Devils kit table is saved in Alexandria (`fo4-parts-index`, draft branch).

## Next, in order

1. **Owner decides what ships** (all eleven frames, or fewer; Fury is the favourite). Tune from their screenshots: usually one slot swap per round (slots are independent; the kit table and `CUFF_BY_KIT` are the knobs). Fury's knobs: `REAR_SQUASH["kfury"]` (0.5; try 0.35 or 0.25), `EXTRA_SCALE["kfury"]` (0.85).
2. **Unarmored** (quick: the body and gloves, no plates, still paintable) and **Nukatron** (extract Nuka-World's `meshes/actors/dlc04/nukatron/` parts, no paint record; find a white glove and collar source).
3. **Mod slots and presets** (agreed in principle; values deferred until the looks are done): see the earlier handoff's item 2 text, kept in `~/Games/assault-build/snapshots/baseline-20261203/handoff.md`. `omod_systems()` in `buildplugin.py` is the working pattern; Hydraulic keeps Strength and Endurance +2 built in.
4. Release prep: description and notes (the "idle animations may clip with larger armor pieces" line, the back plates sticking out), licensing per `docs/decisions.md` (2026-11-26).
5. Graduate the scripts to `fo4-assault-frame/build/` when the owner says.

## Unverified (say so; do not claim in game)

- Voltaic's paint (believed to work like the others) and whether its hose loops clip while running.
- Paint on the Wasteland frames' plating and on the forearm's base plate (believed to work: same material; the Actuated's yellow was seen); the recoloured spike and clasps do NOT take paint.
- The barrel wrap is soft (about 11 pixels per unit, the plating's own density); the owner called the result good.
- Male characters; first-person arms; clipping with capes and backpacks behind the wide backs.

## Working with the owner (see `refs/working-with-chris.md`, memory notes)

- Terse, opinion first; **replies about one screen** (long material goes in a file). They test in game and send screenshots, usually several at once; they may reply "ok" and keep posting. **One change per round**; when unsure, build several options and put them on different frames (it worked well: "put some of the options on different models, I can look at the various ones and say which looks best, your choice").
- **Measure, do not guess**: render, then measure (placed sizes, UV islands, part extents along the forearm axis), then build. A render shows shape, not texture: say what a render cannot show. Several failures this session were silent (an empty model written for a missing path; a stale picture from a crashed build): check the output, not just the exit code.
- Borrow the game's own shapes and textures over generated ones (the generated cuff ring failed twice); when a texture is wrong, recolour the authored one before projecting UVs.
- Ask before: installing (always), deleting files they might hold. Alexandria memory may be written without asking (standing permission); `docs/decisions.md` needs approval.

## Open questions

- Which frames ship; whether the three Wasteland frames that stick out (Merciless, Devil, Raider) stay "for completeness".
- Nukatron: which white suit or texture for the hands and collar.
- Hydraulic head frame and hands (left out): wanted back?

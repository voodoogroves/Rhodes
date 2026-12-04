# Handoff: fo4-assault

Updated: 2026-12-03 (night), from VS Code on Steam Deck. Rewritten whole at the end of a long session; the previous, much longer handoff (with every round's detail) is in `~/Games/assault-build/snapshots/baseline-20261203/handoff.md`.

Working name **FO4-Assault**. Repo: `~/Repos/fo4-assault-frame` (README only so far; the scripts still live here in `scratch/fo4-assault/scripts/` until the owner says to move them). Never commit game assets (`docs/decisions.md`, 2026-11-24); only the owner commits.

## What it is now

**Assaultron frames worn as underarmor, on the Assaultron's own metal body.** The player's body is hidden (body slot 33) and replaced by the game's own robot torso, legs and arms (the robot is the player's height, so one plain shift places them), with the player's head, a wetsuit neck collar, wetsuit forearm sleeves and wetsuit gloves. Each *frame* is one armor record that bundles the body and its plating (slots 33 to 45), so no other armor layers on it (equipping vanilla chest, arm or leg armor takes the whole frame off) and nothing can be worn on a normal body by itself. Vanilla female body only (owner, 2026-12-02); male is untested.

**Two frames (owner, 2026-12-03: separate frames, one per type; Voltaic and Actuated later):**
| Item | ID | What it is | Stats |
|---|---|---|---|
| **Assault Frame - Stealth** | ARMO `03000818` | the robot body with the game's factory Assaultron armor plates (the Assaultron Dominator's own set) bound in, plus gloves | 71 / 71 / 22 (damage, energy, radiation), weight 24 |
| **Assault Frame - Hydraulic** | ARMO `03000850` | the Automatron Hydraulic frame (front armor, back power pack, waist ring, legs with hoses and swivels, arm armor) on the same body; no head, no hands | 225 / 225 / 75, built-in systems (see below), recipe at the chemistry station |

Both carry the **Paint** slot: 18 paint mods (Original Finish, No Paint, Dark Gray, Brown, Black, Dark Green, Pink, Yellow, White, Red, Orange, Manila, Gray, Olive Green, Light Blue, Dark Blue, Blue, Aqua), free, each one the game's own robot-workbench material swap (`DLC01Robot_Base<Colour>`). Naming rule: `Assault Frame - <Type>`.

## State of the build (read before doing anything)

- **Just built, NOT installed:** the cleanup build (2026-12-03). The owner will install and test it. What is in the owner's game right now is the previous build, which still has the old test items (old Hydraulic suit, stealth legs, plate items, test frames, arm-turn test). Build output: `~/Games/assault-build/Assault/`; the earlier whole state: `~/Games/assault-build/snapshots/baseline-20261203/` (mod, scripts, handoff).
- The cleanup build has: plugin `Assault.esp` (2 ARMO, 12 ARMA, 19 OMOD, 19 COBJ, 3 KYWD, 1 MGEF, 2 ENCH) and 11 models in `Meshes/Assault/Armor/`: `AssaultChassis` (body), `AssaultPlate{Chest,ArmLeft,ArmRight,LegLeft,LegRight}`, `AssaultHydra{Chest,ArmLeft,ArmRight,LegLeft,LegRight}`. All 11 are byte-identical to the snapshot's, so the tuning is unchanged. Nothing else (no materials, textures or other models): everything is the game's own.
- **Save before loading the cleanup build**: items from the removed records disappear from a save. Removed (IDs never reused): ARMO `03000810` to `03000817`, `03000819` to `0300081F`, `03000860`; ARMA `03000800` to `03000807`, `0300080E`/`0300080F`, `03000861` to `03000864`.

## Build and install

```
cd ~/Repos/Rhodes/scratch/fo4-assault/scripts
bash build.sh            # extracts from the installed game, writes models and plugin to ~/Games/assault-build/Assault (about a minute)
bash install-mo2.sh      # game CLOSED: clean install into MO2's mod "Assault"; refuses if Fallout4.exe runs
```
- Run one build at a time with `ulimit -v 6000000` and a `timeout` (memory habit). The installer does a clean install of our folders (so deleted files do not linger) and keeps `meta.ini`.
- **Install only with the game closed.** Check from the host: `flatpak-spawn --host pgrep -f 'Fallout4\.ex[e]'`. If it runs, queue a background command that waits for it to exit, backs up `mods/Assault` to `~/Games/assault-build/backup-installed-<time>/`, installs, and verifies with `cmp` (done many times this session). The owner says "game is closed, go ahead and install" each time; they unequip and re-equip to refresh models; a fresh `additem` is only a fallback.
- Console commands (the owner's console shows only about 6 to 8 lines, hence the cleanup): `help "Assault Frame" 4 ARMO` (two lines now), then `player.additem <id> 1`.
- Needs Automatron and Far Harbor; `baunpack` (`~/.local/bin`), and the Rhodes scripts `scripts/nif/nifpreview.py`, `scripts/esp/esp.py`, `scripts/fo76utils/esmrec.py`.

## Scripts (`scratch/fo4-assault/scripts/`)

**Run by `build.sh`:** `writebody.py` (the body, the plates, the wetsuit sleeves and collar; the arm fit; the soft shoulder), `writehydra.py` (the Hydraulic parts; `HIP_KEEP = 1.0` is a switch for pulling the leg hardware in, off), `buildplugin.py` (the plugin).
**Libraries they use:** `hydraplace.py` (maps a part into the body's space through a shared bone), `cpoints.py` (reads connect points), `writeframe.py` (NIF writer, vertex packing, `build_geometry`, `BONES` map), `writelegs.py` (helpers: `skin_index`, `find`, `merge`), `fitlib.py` (`Body`, arm and leg fits, `rot_to`), `fitshin.py`/`wrapmock.py` (imported by writelegs; geometry helpers).
**Picture and check tools (not in the build):** `posesim.py` (bends the arm chain from the real skeleton to check separation), `mockup_warmonger.py` (plates on the body), `fitlegs.py`.
**History, not run:** `makeshadow.py`, `makeblack.py`, `armturn.py` (the lower-arm turn: see below), `poke.py`.
Extracted game meshes (game-derived, never committed): `~/Games/assault-build/extracted/{robot,wet,stealth-dominator,warmonger,skeleton,skeleton-robot,gloves,pa,paint,vault,...}`. Study pictures: `~/Downloads/assault-stealth-dominator/` and `~/Downloads/assault-warmonger/` (render pictures; the stealth one is the whole body-layer story).

## How it is made (the short version; details in Alexandria `fo4-fitting-to-the-player`, `fo4-parts-index`)

- **Container:** the Marine wetsuit outfit model (`foutfit.nif`) holds the bone nodes and the skin; every shape is written onto it (`write_piece`), skinned with the container's own skin instance. The robot's bone weights are mapped to human bones (`BONES`); rigid robot parts ride the **swing bone** (`UpperArm_skin`), never the twist bones.
- **Body:** `dlc01_torsoassaultron`, `dlc01_legsassaultron`, `dlc01_armleft/rightassaultron` with `z' = z * 1.015 - 120.6`. Torso not narrowed. Own UVs and materials (the game's dark weathered Assaultron metal).
- **Arms:** the robot arm is a 25 unit upper arm and a 6 unit stub (the claw or weapon mount); fitted in two segments on the exact joints read from the skin data (`BSSkin::BoneData`: origin = `-R^T T / s`), the stub aligned by the robot forearm bone's own axis (turned about 35 degrees onto the human forearm), the wetsuit's forearm filling from the stub to the glove (flat cut square to the forearm axis, top ring weighted to the stub's bone, easing over 4 units). **Soft shoulder:** the clavicle-weighted housing parts blend chest-to-collarbone by distance from the body, collarbone share 0.5 (`COLLAR_SHARE`; owner's A/B in game: half, indistinguishable from none in third person, still holds in a block).
- **Plates:** factory Assaultron armor, no fitting (same shift). **Hydraulic parts:** each part is skinned to the robot skeleton, so it is mapped through a bone it shares with the body (`hydraplace.py`; checked against the factory plates to 0.00 units); connect points do NOT place skinned parts.
- **Paint:** our own attach point `ap_Assault_Paint` (`03000826`) and target keyword `ma_Assault_Paint` (`03000827`); OMOD property MaterialSwaps (armor property index 13, value type 4 formid, function 2 add, flag 441); recipes have no components (vanilla paints are free).
- **Hydraulic built-in systems** (OMOD `03000824`, attach point `03000820`, default object template): Strength +2 and Endurance +2; falling damage +100 (ENCH `03000823`); jump height +2.5 (MGEF `03000821`, ENCH `03000822`); Strengthened x3 (limb +60), Weighted, Dense (vanilla enchantments). Keyword `ma_armor_Combat_Torso` (`00121FBD`) is on the Hydraulic so the systems mod attaches.
- **ID map (our file's number is 03; light plugin, console IDs start `fe...`):** ARMO `818`, `850`; ARMA `808` (body), `809` to `80D` (plates), `851` to `856` (Hydraulic, `856` its body addon); KYWD `820` (systems AP), `826` (paint AP), `827` (paint target); MGEF `821`; ENCH `822`, `823`; OMOD `824` (systems), `828` to `839` (paints); COBJ `825` (Hydraulic recipe), `83A` to `84B` (paint recipes). **Next free: `0300084C` to `0300084F`, then from `03000870`. Never reuse a retired ID.**

## Decisions made with the owner (2026-12-02/03)

- The robot's own body is the body layer (a "body replacer" outfit), not plates over the human body; plates-over-body failed (flat, off the leg, chrome) and is also why Graf's sets look thick.
- One bound record per frame; separate frames per type; naming `Assault Frame - <Type>`. Old human-body Hydraulic suit dropped.
- **Take some built-in capabilities off each frame and give each a handful of customisation choices** (mod slots, below); the base stays light.
- Keep the antenna on the rear plate. No helmet (the game's Assaultron helmet can be worn). Hands: the player's, in wetsuit gloves.
- **No lower-arm turn, no hip-hardware pull-in; release note instead: "idle animations may clip with larger armor pieces".** (Tried: at rest the hand passes through the Hydraulic hip motor disc; turning the lower arm 10 degrees moves the visible hand about 3 units out but the Pip-Boy sits wrong and held weapons are out of the hand. `armturn.py` and `HIP_KEEP` are the shelved options.) A custom race with its own skeleton is the real long-term route to a different rest pose (power armor does it), maybe later; no Fallout 4 mod was found that swaps idles by worn armor; the Creation Kit "Subgraphs" page was unreadable (403).
- Vanilla armor over a frame equips but clips (chest worst, then standard-combat arms, shoulders, lower legs; heavy combat armor better): accepted; bound frames make it moot.
- The Warmonger plates (Wasteland tier 10) fit the robot body natively (the same shift) and could return as a plate tier; the PAX session has since dropped PAX's third set (see `docs/decisions.md`). Not planned for the frames yet.

## Next, in order

1. **Owner installs the cleanup build and tests** (checklist below). Fix what they report.
2. **Mod slots and presets** (agreed in principle, to tune): named attach points on each frame ("Left Arm Mod", "Right Arm Mod", "Chest Mod", "Leg Mod"; the workbench lists slots by the attach point's name, as our "Paint" proves), each with None plus two mundane options (small armor-rating steps like the metal armor ladder, craftable with steel and adhesive, gated by Armorer ranks as the robot workbench is) and two or three presets reusing the game's own legendary armor effects (vanilla OMODs `mod_Legendary_Armor_*` point at ENCH records we can reference as the Hydraulic suit references vanilla ones): Chameleon, Less Damage Standing Still, Less Damage Blocking/Sprinting, Low Health Slows Time, Reflect Damage, Resistances Rise as Health Falls, Fall Damage Immunity, Speed, AP Regeneration, AP Cost, Strength and Endurance, Agility and Perception, Luck. **Hydraulic keeps Strength +2 and Endurance +2 built in (its identity); the jump assist, fall protection, limb reinforcement, Weighted and Dense become choices** in the leg, arm and chest slots; Stealth keeps none built in (owner to confirm). Offer each preset in one slot only (no stacking). Technical: ARMO OMOD properties seen: Enchantments idx 0, Keywords idx 3, Rating idx 6, AddonIndex idx 7, ActorValues idx 10, ColorRemappingIndex idx 12, MaterialSwaps idx 13; armor mod COBJs have no workbench/category fields (CNAM omod, FVPA, optional perk CTDA, INTV); `omod_systems()` in `buildplugin.py` is the working pattern; test each preset in game (some dynamic ones need conditions on the perk entry, per `fo4-gotchas-records`). A visual add-on needs connect points in our models (not authored; stretch); a model swap per slot is limited because the item has one addon index.
3. **Voltaic (`_09`) and Actuated (`_01`) frames** by the same shared-bone method (`hydraplace.py` / `writehydra.py` take a tier; the `assaultronconstruction*_09/_01.nif` parts are extracted by `build.sh`'s robot pattern). Hands and head for the Hydraulic were left out.
4. Release prep: description and notes (the animation-clipping line), licensing per `docs/decisions.md` (2026-11-26), the Alexandria note on animation limits (proposed, not saved: armor cannot change the rest pose; options and what was researched).
5. Open smaller items: the Stealth frame's gloves/sleeves/collar are the wetsuit's (black) and unpainted by design; first-person arms are not touched; male characters untested (the body is skinned to the female bones; shoulder joints differ); Nukatron colours (separate Nuka-World part models in `meshes/actors/dlc04/nukatron/`, no paint record) not mined; heel (a cup was tried and removed; the robot foot is the foot now, the owner says feet and ankles look good).

## Owner's test checklist for the cleanup build

1. Save; install; `help "Assault Frame" 4 ARMO` shows two lines; add and equip each.
2. Stealth: one equip gives body, five plates, gloves; vanilla chest, arm or leg armor takes the whole frame off; paint options show at an armor workbench and each is free.
3. Hydraulic: chest with back unit, waist ring, legs with hoses and swivels follow the animation; arm armor follows the arm; the built-in effects show (Strength and Endurance +2, falling, jump, limb); the recipe at the chemistry station builds it.
4. Shoulders in a block and running in third person (soft shoulder), the stub and sleeve at the elbow and wrist, the collar at the back of the neck.
5. Report with screenshots, no menu open, same camera angle when comparing.

## Working with the owner (see `refs/working-with-chris.md`, memory notes)

- Terse, opinion first. They test in game and send screenshots; **one change per round**, and when unsure build an A/B pair and let them pick (the shoulder test settled in one trip). Show pictures or numbers before building; say plainly what is unverified. They decide scope ("not bothering" is a fine answer to an expensive fix).
- **Measure, do not guess:** the arm and shoulder took many rounds until the joints were read from the skin data and the bone hierarchy from `skeleton.nif`; the Hydraulic placement took four tries until the shared-bone method was found and validated on a known part. Check a method on something whose answer is known.
- Ask before: installing (always), deleting records or files they might hold, saving to Alexandria (propose where, then save). Alexandria notes saved this session (uncommitted, branch `draft`): `fo4-fitting-to-the-player` (robot body as body layer, shared-bone mapping, soft shoulder, joints from skin data), `fo4-gotchas-build`, `fo4-parts-index` (plate tier table, robot paint, Dominator facts).
- Pre-release: breaking saves for cleanup is acceptable if they are told first.

## Open questions

- Which presets, which slot, what costs and perk gates (item 2).
- Does Stealth keep any built-in effect?
- Hydraulic head frame and hands: wanted back, and how?
- Graduate scripts to the repo `fo4-assault-frame` (`build/`): when the owner says.

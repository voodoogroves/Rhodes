# Handoff: fo4-assault

Updated: 2026-12-04 (evening), from VS Code on Steam Deck. Rewritten whole after the **table-driven build**: every Armor option in `tiers.md` is built into the plugin, with its own on-hit effects, a first-person arm rule, a workbench picture and a test logger. The earlier handoffs are in git history; snapshots of the mod are in `~/Games/assault-build/snapshots/` and every install is backed up in `~/Games/assault-build/backup-installed-<time>/`.

Working name **FO4-Assault**. Repo: `~/Repos/fo4-assault-frame` (README only; the scripts live here in `scratch/fo4-assault/scripts/` until the owner says to move them). Never commit game assets (`docs/decisions.md`, 2026-11-24). Only the owner asks for commit, push and merge; they have asked each time this session. Never commit to `main`: work on `dev`, PR, merge when asked.

## Start here (new session)

1. Run context prep for the project (`python3 ~/Repos/Rhodes/scripts/memory/memindex.py ~/Repos/fo4-assault-frame`), read the "Read now" docs, then this file and `tiers.md`.
2. **State at the end of the last session (2026-12-04):** the installed mod equals the latest build (`diff -rq ~/Games/assault-build/Assault ~/Games/mo2-lint/mo2-fallout4-steam/mods/Assault` is empty), and the scripts, `tiers.md` and this handoff are merged to `main` in Rhodes (Alexandria's `fo4-modular-armor-mods` too). The test logger is built in. **Nothing from the last two builds has been run in game: the first job is the play-test below.**
3. The owner will test and send screenshots. Give them a go-ahead line to say: "game is closed, go ahead and install". The logger gives them OK popups to screenshot (worn option on equip; seen / not seen when a fight ends).

## What it is: ONE frame, everything is a mod

**`Assault Frame`** (ARMO file id `03000920`, plugin edid `AssaultFrameModular`): the Assaultron's own metal body as underarmor, a bound item (slots 33 to 45), vanilla female body only. The owner gets it by console. Everything else is a mod at the armor workbench:

| Slot | What it holds |
|---|---|
| **Armor** | 12 options (tiers below). Each swaps the whole visible frame (`AddonIndex` group) and adds DR / ER / RR, weight, value, effects and a recipe with two perk gates |
| **Paint** | the 18 free robot-workbench colours |
| **Chest, Left Arm, Right Arm, Left Leg, Right Leg Lining** | 52 options cloned at build time from vanilla's METAL armor linings (utility, not armor) |

**The frame itself carries** (owner: "assume the poison resist is on the FRAME"): 10 / 10 / **60** (damage / energy / radiation) and **25 poison resistance**. Every option's DR / ER / RR in the table is the **total**; the plugin subtracts the frame's 10 / 10 / 60.

**Loose mods:** every option has a `miscmod_` item; removing a mod returns it and reinstalling costs nothing.

**Console ids are not the file ids** (light plugin): `FE` + load-order number (three digits, changes) + the **last three digits** of the file id. `help "Assault Frame" 4 ARMO`, then `player.additem <id> 1`. The ARMO ending `920` is the modular one. Give the owner the last three digits only.

**Ghouls for testing:** `player.placeatme 0022B62D 5` (leveled feral ghouls, no legendaries), or in game with the logger: `cgf "Assault:RiderLog.SpawnGhouls" 5`.

## The spec: `tiers.md` is the source of truth (the owner edits it OFF the Deck)

One table, **"The spec"**: every option with look, role, lean, DR / ER / RR, effects, carry weight, gate (two perks and the level they imply), materials, include, status. Below it: a robot-workbench reference table, the sources (per-piece numbers, the robot's "magical" effects), the vanilla effect menu and the notes (calibration, tuning decisions, dropped options). **The plugin's `OPTIONS` tuple in `buildplugin.py` is written from this table by hand: change both together.** Tiers as built (level = the perk gate, Automatron starts at about 15 so gates under 15 mean "at once"):

| Tier | Option | DR / ER / RR | Gate (level) | Effects (poison resistance is on the frame) |
|---|---|---|---|---|
| 0 | Unarmored | 10 / 10 / 60 | free | console item, separate bound frame `910` |
| 1 | Armored | 71 / 71 / 60 | Armorer 1 + Science 1 | Bolstering, Troubleshooter's |
| 1 | Grim (was Raider) | 54 / 54 / 60 | Armorer 1 + Blacksmith 1 | poison on melee hit, Hunter's; +14 lb |
| 2 | Devil | 63 / 63 / 60 | Armorer 2 + Blacksmith 2 (16) | bleed + poison on melee, Assassin's, Cunning; +21 lb |
| 2 | Invader | 100 / 100 / 75 | Armorer 2 + Science 2 (17) | Chameleon, Cunning, Cloaking |
| 2 | Actuated | 120 / 120 / 75 | Armorer 2 + Robotics Expert 2 (19) | Sprinter's, Fortifying |
| 2 | Merciless | 100 / 100 / 60 | Armorer 3 + Blacksmith 2 (25) | bleed + irradiate, Fortifying, Titan's; +21 lb |
| 3 | Voltaic | 155 / 195 / 90 | Armorer 3 + Science 3 (28) | +10% energy damage on every attack, EMP field, Powered, Sharp, VATS Enhanced |
| 3 | Fury | 150 / 150 / 75 | Armorer 3 + Blacksmith 3 (29) | bleed + irradiate + poison, Sprinter's, Powered; +35 lb |
| 3 | Hydraulic | 200 / 200 / 75 | Armorer 4 + Robotics Expert 2 (39) | Strength +2, Endurance +2, higher jumps, no falling damage |
| 3 | Infiltrator | 145 / 145 / 75 | Armorer 4 + Science 3 (39) | the Chinese suit's stealth (own enchantment), Powered, Sprinter's, Cunning |
| 3 | Warmonger | 170 / 170 / 90 | Armorer 4 + Blacksmith 3 (39) | bleed + irradiate on melee, Punishing, Duelist's, burns attackers; +35 lb |

**Dropped:** Gorgon (too like Fury; its legs live on in Fury, its slot is reserved), Primal (no option; its waist plate is on every rough frame and its flat back and left arm are in Devil). Their old bound frames are still in the plugin.

**Rules the owner set:** carry weight is **frame weight per piece, never a carry penalty** (+2 / +3 / +5 lb a piece for tier 1 / 2 / 3 rough frames, seven pieces); effects budget about 1 to 2 / 3 / 5 by tier; DR varies inside a tier (bleed earns armour); gates are two perks (Armorer plus one of Science / Blacksmith / Robotics Expert); materials come from the robot recipes for the same pieces and rise with tier (Armored 42, Actuated 66 etc.); **the on-hit riders stay melee-only** (the owner chose a ranged-friendly extra effect on a frame over ranged riders); calibration targets are Ballistic Weave 110 + five heavy shadowed 221, heavy polymer 246, light shadowed 169 (Hydraulic 200 is "very right").

**Waist plate:** every rough frame (Warmonger, Merciless, Fury, Devil, Grim) wears Primal's waist plate (the only Wasteland waist piece the robot has).

## How the build makes it

- **Effects cloned from vanilla legendary armor mods** (`EFFECTS`, `vanilla_effects()`): the enchantment, effect keyword and actor-value properties are copied from the OMOD (generic "is legendary" keywords dropped): Bolstering, Sprinter's, Fortifying, Cunning, Sharp, Powered, VATS Enhanced, Chameleon, Duelist's, Punishing, Troubleshooter's, Hunter's, Assassin's, Titan's, plus Far Harbor's Cloaking, burn and freeze attackers (`DLCCoast.esm`, our second master).
- **Own on-hit effects, no script** (`own_effect_records()`, ids from `03000D00`): bleed, poison, radiation. A constant enchantment adds a hidden perk; the perk applies a spell on a hit (perk entry 51, "apply combat hit spell") **only when the weapon is 1H, 2H or unarmed** (three `HasKeyword` conditions joined by OR, type byte 1); the spell holds the effect entries of a vanilla weapon enchantment (bleed `EnchWeapModBleed`, poison `ench_mod_LegendaryWeapon_DamagePoison`, radiation `dtRadiationEnchDeathclaw`). The method was proven in PAX (the bladed arm, in game).
- **Voltaic's energy**: reuses the **robot's own perk** (`DLCRobot.esm` `DLC01Bot_EnergyDamagePerk`, local `001291`) through our own add-perk enchantment, and sets the robot's value (`DLC01Bot_EnergyDamage_AV`, `001292`) to 10 on the option (the perk reads 1% a point: +10% of each hit as energy damage, melee and ranged; the owner said it boosts ranged on robots). **The EMP field** is vanilla's `mod_Lining_FieldGen_EMP_CloakEnchantment_4` (`000BA46C`): the same effect Nuka-World's Overboss torso carries (energy damage 4 a second nearby), without a fourth master.
- **Infiltrator's stealth** (`STEALTH_ENCH`): one constant enchantment: Chameleon 50 (`000976E0`) while sneaking and AP above 1 (conditions 286 and 14), plus a 2-point AP drain (`0003E060`) only while sneaking and moving (conditions 25 and 286). Written from the Chinese Stealth suit's spell, no script, no CC dependency.
- **Ground and workbench picture** (`make_ground.py`): the workbench hologram is the item's ground model, so the frame uses `Meshes/Assault/AssaultFrameGO.nif`: a **static** copy (20-byte vertices) of the chassis (without the wetsuit sleeves and collar) and the five factory plates, in the shell of the wetsuit's own ground model (collision, shader, texture layout), scaled 0.22 and lifted 6, with the factory rear plate's antenna triangles removed (they skewed the centre). Every mod shows the same picture (the preview comes from the item).
- **First-person arms** (`make1st.py`): the game shows an armor's arm model at the camera and uses `<name>_1st.nif` beside the model if present. Rule: keep only parts skinned mostly to the forearm or hand (via Rhodes `scripts/nif/trimparts.py`), for Voltaic, Warmonger (Rough10), Merciless (Rough09), Grim (Raider), Fury, Devil, Gorgon; Hydraulic and Actuated untouched. A left arm (all upper arm) becomes one tiny part.
- **Marker keywords** (`03000D40` + option index): one per option so a script can name the worn option.
- **Test logger** (`papyrus/Assault/RiderLog.psc`, `scripts/compile.sh Assault:RiderLog`, built in unless `ASSAULT_TEST_LOG=0`): an `ActiveMagicEffect` on every option (the Medic Pump effect's data with our script, as PAX). On equip: an OK popup with frame worn, option (from the markers), riders present, the energy value, fields and STR / END / PER / AGI. While fighting it watches `GetAllCombatTargets()` and tallies bleed / poison / radiation effects; **when the fight ends an OK popup says seen / not seen against what the option should do**. Debug.Trace also writes lines (only if script logging is on in the ini). Limits: base Papyrus cannot list worn items or read the console target (needs F4SE); radiation may be too brief to see; hits on you (burn, freeze, Punishing, Cloaking) are not covered; **none of it has run in game yet**.
- Plugin ids (light plugin, `0x800` to `0xFFF`): ARMO `920`, keywords `921` to `927`, Armor OMODs `930`, recipes `950`, lining OMODs `A00`, loose mods `B00` / `B10`, lining recipes `C00`, own effects `D00` (bleed `D00` to `D03`, poison `D08` to `D0B`, radiation `D10` to `D13`, energy `D18` to `D1B`, stealth `D28`), option markers `D40`, logger `D60` / `D61`. Masters: `Fallout4.esm`, `DLCCoast.esm`, `DLCRobot.esm`. **Do not reorder `OPTIONS`** (saves hold the ids; Gorgon is skipped by `DROPPED` but keeps its slot).

## Build and install

```
cd ~/Repos/Rhodes/scratch/fo4-assault/scripts
bash build.sh            # extracts from the installed game; writes models, first-person arms, the ground model, the plugin, the forearm material; copies the compiled logger (a few minutes)
bash install-mo2.sh      # game CLOSED: clean install into MO2's mod "Assault"; refuses if Fallout4.exe runs
scripts/compile.sh Assault:RiderLog   # Papyrus (Proton's Wine); the build copies ~/Games/papyrus/out/Assault/RiderLog.pex
```
- One build at a time, `ulimit -v 6000000`, a `timeout`. The installer's check once refused right after the game closed (it was still shutting down): wait a moment and rerun. `flatpak-spawn --host pgrep -fa 'Fallout4\.ex[e]'` from `~` (not from a missing directory).
- **Install ritual:** the owner says "game is closed, go ahead and install" (they have also said "build it", meaning build and install). Check the game is not running, copy `mods/Assault` to `~/Games/assault-build/backup-installed-<time>/`, run the installer, confirm `diff -rq` is empty and the model count. Never install while the game runs.
- **`gh` is `~/.local/bin/gh`** (not on PATH, logged in): `git add` the project files, commit on `dev`, push, `gh pr create`, `gh pr merge <n> --merge` only when the owner says merge.
- Pictures go in `~/Downloads/assault-frames/`. Game-derived: never commit (models, plugin, strings).

## Scripts (`scratch/fo4-assault/scripts/`)

**Run by `build.sh`:** `writebody.py`, `writehydra.py` (all frame models: construction tiers, Wasteland tiers, kits; the forearm piece; the Voltaic glow; the waist plate on every rough frame), `buildplugin.py`, `makeforearm.py`, `make_ground.py`, `make1st.py`. **Tools:** `compile.sh`, `renderframe.py`, `renderpart.py`, `rendertiers.py`, `rendercatalog.py`, `renderfront.py`, `renderstorage.py`, `measurecatalog.py`, `makecuff.py` (shelved). Libraries: `hydraplace.py`, `fitlib.py`, `writeframe.py`.

## Unverified (say so; do not claim in game)

- **Everything from the last two builds has not been run in game**: the own bleed / poison / radiation riders on a live target, Voltaic's energy bonus and ranged effect, the EMP field on a person, Infiltrator's stealth and AP drain, the Far Harbor effects (Cloaking, burn, freeze) on a player, Assassin's / Titan's / Hunter's / Troubleshooter's, the recipes' perk gates and materials, the logger and its popups.
- Do the marker keywords show through `WornHasKeyword`? (If the logger says "no option found", they do not.)
- First-person arms after the `make1st.py` rule (Voltaic's wires, Warmonger's power attacks, Grim's block, Merciless' swing were the complaints); the workbench picture's position (lifted by 6 after "still a bit low").
- Paint on the rough frames' plating and the forearm's base plate; male characters; clipping with capes and backpacks behind the wide backs; the dropped item's physics (it keeps the folded suit's small hull).

## Next, in order

1. **Test in game** with the logger: equip each option (popup), spawn ghouls, fight, read the fight popup; try a ranged fight to see the riders do not apply (by design). Report what fails.
2. Fix what fails (the add-perk chain, the energy value on a player, the stealth drain, markers).
3. Remaining table items: Infiltrator's materials (a Voltaic-sized stand-in), the carry-weight column for non-rough frames, Hydraulic's weight (28 lb is light for 200 DR; try 35), tier 1 and tier 2 against vanilla mid-game armour (not pulled yet), a version of the table for release.
4. Retire the old bound frame items and the old Primal / Gorgon entries; decide the Unarmored's place.
5. **Nukatron** (extract Nuka-World's `meshes/actors/dlc04/nukatron/`; a white suit source for hands and collar).
6. Release prep: description and notes (idle animations may clip; wide backs), licensing per `docs/decisions.md` (2026-11-26); turn the logger off (`ASSAULT_TEST_LOG=0`); graduate the scripts to `fo4-assault-frame/build/` when the owner says. The owner said they will change the workflow and work surface soon: **everything above is committed, pushed and merged.**

## Working with the owner (see `refs/working-with-chris.md`, memory notes)

- Terse, opinion first; **replies about one screen** (long material goes in a file; a table they will edit goes in markdown). They test in game and send screenshots, sometimes several at once, and may reply and keep posting. **One change per round**; build several options when unsure; offer a recommendation, not a survey.
- **Measure, do not guess**; read the game's own records before designing (this session's best moves: reading vanilla legendary mods, the robot's energy perk, the Chinese suit's spell, the PAX hit-effect chain). Say what a render cannot show; say what has not been run in game.
- Ask before installing (they say "game is closed, go ahead and install"); Alexandria memory may be written without asking; `docs/decisions.md` needs approval.

## Open questions

- The tier 3 DRs and weights after a playtest (Hydraulic's 28 lb; Voltaic and Infiltrator may be strong).
- Whether any rough frame should carry ranged riders after all (they chose extra effects instead).
- Per-option workbench pictures are not possible (one picture per item); a loose-mod picture per frame is the only variant.
- Nukatron's white suit source.

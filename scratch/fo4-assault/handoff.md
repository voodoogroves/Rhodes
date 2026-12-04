# Handoff: fo4-assault

Updated: 2026-12-04 (midday), from VS Code on Steam Deck. Rewritten whole after the **modular frame** landed (one frame, mods for everything). The earlier handoffs are in git history; the whole state of the first part of this session (mod, scripts, notes) is in `~/Games/assault-build/snapshots/frames-20261204/`.

Working name **FO4-Assault**. Repo: `~/Repos/fo4-assault-frame` (README only; the scripts live here in `scratch/fo4-assault/scripts/` until the owner says to move them). Never commit game assets (`docs/decisions.md`, 2026-11-24); only the owner commits (they asked this session for commit, push and merge).

## What it is now: ONE frame, everything is a mod

**`Assault Frame`** (ARMO file id `03000920`, plugin edid `AssaultFrameModular`): the Assaultron's own metal body as underarmor (the robot torso, legs and arms replace the player's; the player's head, collar, sleeves and gloves stay). Vanilla female body only. It is a bound item (slots 33 to 45), so nothing else is worn over it. The owner gets it by console or finds it ("assume it is free"). **Everything else is a mod at the armor workbench; all of it works in game** (owner, 2026-12-04: "all seems to be working ... pretty awesome"):

| Slot | What it holds | Verified in game |
|---|---|---|
| **Armor** | one option swaps the whole visible frame (an `AddonIndex` group) and adds DR / ER / RR, weight, value, built-in effects and a crafting cost. Built so far: Stealth (the factory plates + Chameleon), Actuated, Hydraulic | model swaps and swaps back; resistances right (Actuated 120, Hydraulic 225); Hydraulic's jump, Strength and Endurance work |
| **Paint** | the 18 free robot-workbench colours | works across every Armor option |
| **Chest, Left Arm, Right Arm, Left Leg, Right Leg Lining** | 52 options **cloned at build time from vanilla's METAL armor lining mods** (real vanilla names, descriptions, effects, material costs and Armorer perk gates; `Reduced Falling Damage` left out because Hydraulic carries a falling effect) | attach and show in Current Mods |

**Loose mods:** every option has a vanilla-style loose mod (`miscmod_...` item). Removing a mod returns it to the inventory (MODS tab: `Frame Armor: Actuated`, `Aerodynamic (Right Arm)`); **installing from it costs nothing again**. You pay materials once per option, then swap freely. Verified in game. Option names: Armor mods read `Frame Armor: <name>`, linings `<vanilla name> (<slot>)`.

**Console ids are not the file ids**: the plugin is light, so the console id is `FE` + the plugin's load-order number (three digits, e.g. `070a`; it changes) + **the last three digits of the file id**. Get it with `help "Assault Frame" 4 ARMO`, then `player.additem <id> 1`. Give the owner the last three digits, never the `03...` form. The ARMO ending `920` is the modular one.

**The old bound frames are still in the plugin, for comparison only** (the owner asked for the modular frame as the main thing; retire them when the Armor options replace them, saves lose them: acceptable before release): Stealth `818`, Hydraulic `850`, Actuated `870`, Warmonger `880`, Merciless `890`, Primal `8A0`, Devil `8B0`, Raider `8C0`, Gorgon `8D0`, Fury `8E0`, Voltaic `900` (with its glow), Unarmored `910` (body and gloves only, claims only slots 33 to 40 so vanilla armor can be worn over it; a console item). Their models are what the Armor options show. **Stats on all of them and on the three built Armor options are placeholders.**

## The tier plan: `tiers.md` is the source of truth (owner edits it OFF the Deck)

`scratch/fo4-assault/tiers.md` holds the **Ladder** (Armor options by tier), the **Rough frames** table, the robot workbench source numbers, the effect menu and the design notes. **The build will read the Ladder and Rough tables by header name (the last columns are reference only); do not rename headers.** The owner will edit it on another device ("NOT from my little screen"), so it is committed, pushed and merged. Their ladder: 0 Unarmored; 1 Armored (the factory plates, today's "Stealth" look); 2 Actuated, Invader (looks like Armored, legendary Chameleon), Merciless (added at their word); 3 Hydraulic, Voltaic, Infiltrator (looks like Armored, the Chinese suit's stealth). Rough frames: Fury and Warmonger at 3, Gorgon (maybe), Primal and Devil at 2, Raider at 1. Tier effect budget: tier 1 has 1 to 2, tier 2 about 3, tier 3 about 5 static effects; lower tiers craft at about level 15, higher ones at end-game levels with higher costs.

**Design rules the owner gave:**
- Armor options carry nothing that a lining slot also offers (no overlap or conflict).
- **Carry weight is a trade, not a penalty**: a frame may cost carry weight if it buys something (the spiked plates cost carry weight and buy **Punishing**). The robot's own plates take 20 per piece (the vanilla enchantment `ReduceCarryWeight20`); we can use any size, once per frame.
- Their resistance guide: **25 per piece** on the robot (Hydraulic). They set **Hydraulic to 200** (225 was with a head frame). **Their piece count: a base body, front, back, two arms, two legs (about 7); no hands (that is where good weapons go instead of claws) and no head.** My arithmetic to check with them: 7 pieces at 25 is 175, and 200 needs 8; the robot has head, front, rear, waist (a "mid" piece only Hydraulic and Primal have), two arms, two legs, two hands. Pieces we do not use: head, hands, and the waist on most frames (also the satchel storage variants of front and rear).
- The robot's numbers (read from `DLCRobot.esm`): factory plates 4 DR / 2 ER per piece; Actuated 16 / 16; Voltaic 20 / 20; Hydraulic 25 / 25; Wasteland plates 5 to 14 DR and **no** ER. Their effects: "melee **targets** bleed / are poisoned / are irradiated" (spiked and serrated / noxious / toxic plates: effects on what you hit, not reflected damage), energy damage on melee (Voltaic), a stagger chance (Hydraulic front), more melee damage, more or less carry weight. All in `tiers.md`.

## Stealth options (next to build)

- **Invader** = the factory-plate look + the legendary Chameleon (`ench_mod_LegendaryArmor_Chameleon` `001F4D16`: 20%, only while sneaking and standing still).
- **Infiltrator** = the same look + the **Chinese Stealth suit's ability**, which is a Papyrus script applying one spell: Chameleon 50% while sneaking and AP above 1 (moving or still), plus an AP drain of 2 **only while sneaking and moving**. All records are vanilla (`ChameleonEffectArmorMod` `000976E0`, `DisDamageActionPoints` `0003E060`, condition function 25 = "is moving", 286 = sneaking, 14 = actor value), so **write our own constant enchantment with the same two effects and the same conditions, no script, no Creation Club dependency**. Verify in game (the drain should behave as a constant effect). The CC plugin sits in MO2's `overwrite` folder.

## Build and install

```
cd ~/Repos/Rhodes/scratch/fo4-assault/scripts
bash build.sh            # extracts from the installed game, writes models, plugin, forearm material and texture (a few minutes)
bash install-mo2.sh      # game CLOSED: clean install into MO2's mod "Assault" (Meshes, Materials, Textures, Assault.esp); refuses if Fallout4.exe runs
```
- One build at a time, `ulimit -v 6000000`, a `timeout` (there is also `scripts/run-build.sh`). Long builds: run in the background and wait for the notification. **`build.sh` now also extracts `strings/fallout4_en` from `Fallout4 - Interface.ba2`** (the plugin reads vanilla names and descriptions for the cloned linings at build time).
- **Install ritual:** the owner says "game is closed, go ahead and install". Check `flatpak-spawn --host pgrep -f 'Fallout4\.ex[e]'`, copy `mods/Assault` to `~/Games/assault-build/backup-installed-<time>/`, run the installer (it `diff`s the result), report the count of model files (56) and the plugin size. Never install without that go-ahead. A frame item you already hold may lose mods when ids change (pre-release).
- **`gh` is `~/.local/bin/gh`** (not on PATH; logged in): PR flow in the auto-memory note `gh-is-in-local-bin`; merge only when the owner asks (they did, twice).
- Pictures go in `~/Downloads/assault-frames/`. Game-derived: never commit.

## Scripts (`scratch/fo4-assault/scripts/`)

**Run by `build.sh`:** `writebody.py`, `writehydra.py` (all the frame models: construction tiers `10 09 01`, Wasteland `w10 w09 w05 w01`, kits `kdevil kraider kgorgon kfury`, the forearm piece, the Voltaic glow), `buildplugin.py` (the plugin), `makeforearm.py` (the recoloured spike material and texture).
**`buildplugin.py` modular part** (new): `modular_records()` builds the ARMO (INDX groups: 0 the bare frame, 1 Stealth/Armored plates, 2 Actuated, 3 Hydraulic; each group repeats the body addon `03000911` and the wetsuit gloves), the Armor OMODs (`ARMOR_OPTIONS`: AddonIndex SET, rating, weight, value, damage-type adds, enchantments, keywords, actor values), the five lining slots (`LINING_SLOTS`, `LINING_EXCLUDE`) cloned by `vanilla_metal_linings()` from vanilla's `mod_armor_Metal_Lining_*`, loose mods (`loose_mod`, MISC from `03000B00`), recipes (armor options `03000950`, linings from `03000C00`); helpers `p_int`, `p_float`, `p_form`, `p_pair`, `omod_data`, `load_strings`. Id blocks: keywords `921` to `927`, armor options `930`, linings `A00`, loose mods `B00` and `B10`, lining recipes `C00` (light plugin: object ids must stay within `0x800` to `0xFFF`).
**Tools:** `renderframe.py`, `renderpart.py`, `rendertiers.py`, `rendercatalog.py`, `renderfront.py`, `measurecatalog.py`, `makecuff.py` (shelved). Earlier libraries unchanged (`hydraplace.py`, `fitlib.py`, `writeframe.py` with effect items, ...).

## How it is made (additions; the rest is in Alexandria `fo4-fitting-to-the-player`, `fo4-parts-index`, `fo4-gotchas-build`, `fo4-modular-armor-mods`)

- **Armor options swap models with `AddonIndex`** (property 7, function SET), as vanilla's Raider armor Size mods do; the armor shows only the model entries whose `INDX` equals the result, several models can share an index, and the ARMA records are reused across groups. A mod cannot change the item's biped slots, so the modular frame always claims 33 to 45.
- **OMOD properties** (24 bytes each; type, function, index, values): 0 Enchantments, 3 Keywords, 4 Weight (float), 5 Value, 6 Rating (DR), 7 AddonIndex, 9 DamageTypeValues (damage type form + float: energy `00060A81`, radiation `00060A85`), 10 ActorValues, 13 MaterialSwaps; functions 0 set, 1 multiply and add, 2 add. Vanilla lining mods are exactly weight and value multipliers, an enchantment, a keyword and an actor value, so cloning their property lists keeps them identical.
- **Vanilla text** (names, descriptions) is in `strings/fallout4_en.strings` (names) and `.dlstrings` (descriptions) inside `Fallout4 - Interface.ba2` (`dlcrobot_en.*` in `DLCRobot - Main.ba2`): a small id-to-text table, read at build time (never committed).
- The Voltaic glow, the forearm pieces, the kits and Fury are as in the earlier handoff (effect items in `write_piece`; barrel-wrap forearm with a recoloured spike; `KITS`, `EXTRA`, `REAR_SQUASH`).

## Decisions made with the owner this session (2026-12-04)

- **One modular frame** replaces the idea of many frames; the Unarmored item stays as a separate console-only underarmor (option A, bound frame always claims 33 to 45).
- **Tiers** and the **carry weight is a trade** rule (above); Hydraulic is 200; Merciless added at tier 2 ("someone may want it").
- **Linings come from the METAL armor set** (owner: "we can use just the items from metal armor"), in five slots: Chest, Left and Right Arm, Left and Right Leg.
- Stealth is renamed: the plain factory plates become **Armored**; **Invader** and **Infiltrator** are the stealth tiers.
- Voltaic, Unarmored and the forearm look are done; Nukatron (needs a white suit or texture for the hands and collar) is still wanted, later.

## Next, in order

1. **Owner edits `tiers.md`** (off the Deck): numbers, effects per tier (1 to 2 / about 3 / about 5), carry weight and what it buys, which rough frames stay.
2. **Read the table and build from it**: new Armor options for every row (Armored, Invader, Infiltrator, Merciless, the rough frames, Voltaic), costs and level gates per tier (a recipe condition greys a recipe out; a global hides it until a level), effects from the menu. Reuse existing model groups for same-look options. Check each effect on a player (robot-written melee effects and the carry enchantment are unverified).
3. **Infiltrator's stealth** (above), then **Punishing and the carry trade** on the spiked frames.
4. Retire the old bound frame items when the Armor options replace them; decide the Unarmored's place.
5. **Nukatron** (extract Nuka-World's `meshes/actors/dlc04/nukatron/`; no paint record; white gloves and collar source).
6. Release prep: description and notes (the "idle animations may clip with larger armor pieces" line, wide backs), licensing per `docs/decisions.md` (2026-11-26). Graduate the scripts to `fo4-assault-frame/build/` when the owner says.

## Unverified (say so; do not claim in game)

- The robot's melee effects (bleed, poison, irradiate, energy, stagger) and `ReduceCarryWeight` on a player; Infiltrator's constant-effect AP drain; level-gated recipes.
- Paint on the Wasteland frames' plating and on the forearm's base plate (believed to work); the recoloured spike does not take paint.
- Male characters; first-person arms; clipping with capes and backpacks behind the wide backs; Voltaic's hose loops while running.

## Working with the owner (see `refs/working-with-chris.md`, memory notes)

- Terse, opinion first; **replies about one screen** (long material goes in a file; for a table they will edit, a markdown file). They test in game and send screenshots, often several at once, and may reply "ok" and keep posting; "sorry hit enter too fast" is a half message: wait. **One change per round**; build several options and put them on different frames when unsure.
- **Measure, do not guess**; read the game's own records before designing (this session's best moves were reading vanilla's Raider armor, lining mods, loose mods and the Chinese suit's spell). Say what a render cannot show. Check the output of a step, not just its exit code.
- Borrow the game's own shapes, textures and records over generated ones.
- Ask before: installing (always), deleting files they might hold. Alexandria memory may be written without asking; `docs/decisions.md` needs approval. The owner asked for commit, push and merge this session: merge only when asked.

## Open questions

- Their piece count and the Hydraulic arithmetic (7 pieces at 25 is 175; 200 needs 8).
- Which rough frames ship; the Armor slot has about 13 options if all marked yes or maybe.
- Voltaic's role (tier-3 roles: Hydraulic brute, Infiltrator ghost, Voltaic open: energy or tech?).
- Nukatron's white suit source.

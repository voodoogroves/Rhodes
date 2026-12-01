# Handoff: pax
Updated: 2026-12-01 (evening), from Steam Deck (VS Code)

**Any other device (phone, iPad):** branch from `dev` and open the PR into `dev`.

One PAX work stream, one handoff: this file. Area notes hold the detail.

## Now (2026-11-29, evening)
- **The Raider set works in game** (owner, 2026-11-29): six crafted Scrappy pieces with their junk, the torso's shotguns firing on block, arm effects, first-person arms.
- **The mod lives in `fo4-pax`:** `build/build.sh` then `build/install-mo2.sh` make the MO2 mod "PAX" (`PAX.esp`, 8 models, 1 script). Change the mod there.
- **"PAX" works as expected in game** (owner, 2026-11-29, on a fresh save from just after leaving the vault). Pieces crafted under the old plugin are gone from saves and need recrafting.
- The old test mods are in `~/Games/pax-archive/` on the Deck; the old builder is in Alexandria `historical/pax/`.

## First release (owner, 2026-11-29)
| Item | State |
|---|---|
| Holotape that gives the advanced training options | Not built |
| Recipe among those options to craft a training helmet if it is lost | Not built |
| An already crafted training helmet, found in the world | Helmet model built (test plugin); not placed |
| Holotape that teaches the Scrappy Raider plans | Tape not built (unlock method passed in test); the armor works |
| Separate holotape that teaches the Super T45 plans | Armor not designed |

Picking up any holotape gives the base one with the overview and that subject; finding another unlocks its section. Design: [`lore/notes.md`](lore/notes.md).

## Next
**Super T45 build (agreed 2026-12-01; design and tests in [`sets/notes.md`](sets/notes.md)).** One piece per round, each seen in game before the next.

Done, in `fo4-pax` branch `feature/super-t45-arm` (PR not yet opened):
- **Round 0, model merger and green** (built, offline checks): `models/writesuper.py` appends the placed shield to the vanilla `pa_t45_larm.nif` (vanilla blocks kept; `--first` writes the green first-person arm); `models/makegreen.py` writes a green palette and `PA_T45_Super.bgsm` (the T-45's diffuse is a grey mask, the colour is the palette). `models/mounts.py` now starts the first block at 4.0 and lists every missed point (the T-45 elbow end has a hole at 3.0). `build/build.sh` builds all of it (about 3 minutes).
- **Round 1, left arm records** (installed in MO2 "PAX"): `PAXSuperArmLeft` "Super T-45 Left Arm" is the vanilla T-45 arm with its default combination and our model; one constant enchantment gives +1 Strength (AbFortifyStrength) and adds the blocking shield perk (explosions x0.5, all damage x0.8, only while blocking); the recipe uses up a T-45 left arm and the Heavy Gauntlets, no other cost, at the power armor station under Utility; naming rules turn "T-45" into "Super T-45". IDs `0x010008D0` to `0x010008D6` (model mod, piece, recipe, perk, effect, enchantment, naming); the next free is `0x010008D7` (never reused).
- **In game (owner, 2026-12-01):** the recipe works, the name is right, **Strength 12** (frame 11 + 1), the **shield placement looks good** held in a block (`tfc 1` freezes the world to look). The green reads as bright lime, flat and clean beside the rusty suit: the palette recolour kept the brightness of the brightest entries and dropped the wear; variants with less brightness and some rust blended in are next.
- **Not yet checked:** the shield numbers on the real piece (grenade `000EEBED`; timing by hand was too hard, use the test mod's `cgf "PAX:SuperTest.Blast"` with "PAX Super Test" ticked and no `Shield` helper; expected about 53 not blocking, about 0 blocking), the first-person arm, whether the recipe eats a workshop arm.

Next rounds (one piece each, seen in game before the next):
2. Right arm (bladed helmet along the upper arm, wrist wrap), helmet (bearskin cowl; needs Far Harbor and a Yao Guai Hide), torso (heavy armor plate, waistcloth), legs (wraps, shin chains, cage knee). Each follows `super_arm()` in `build/build_plugin.py` and `writesuper.py`. The mockup script is `~/Downloads/PAX-t45-ideas/mock_t45.py` on the Deck.
3. The disguise: wear all six; reuse `PAX:SuperDisguise`; the full-set check needs a keyword or a count of worn pieces.

Also waiting: the training helmet into the PAX build with its tape, and the Raider tape (details in the old list below).

1. Hat: **the model is finished and passed in game** (owner, 2026-11-29; MO2 mod "PAX Hat Test": T-45 helmet, bolt-ons, hazard sign, glowing light, wires). Next: move it into the PAX build with the hat tape, its recipe and a found copy, all in Sanctuary for testing. Ground model is still the plain T-45; the neck cover is parked.
2. Build the Raider tape on the proven mechanism: a global gates the Raider recipes, a pickup tape sets it. The base PAX holotape (terminal menu with conditional entries) is still untested.

Discovery test **passed in game 2026-11-29** (lore notes, "First discovery test"): a locked recipe is hidden, a tape taken from the world or a container unlocks it and removes itself, and the unlock survives a reload.

Also: Super T45 brainstorm is in `attachments/notes.md` (2026-11-29). Raider check: remove the welded lining from a Scrappy piece and read its look, name and values. Predicted from the build script, untested: stays Scrappy; torso 400/200/100, helmet 200/100/50, limbs 200/50/25 (health/armor/energy).

Super T45 (agreed 2026-11-29, details in `attachments/notes.md`): new item consuming a basic T-45 piece, upgraded normally at the station (fallback: crafted at F), no base record overrides, no stats beyond T-45 except modest poison and chemical resistance. Open: shield and piston layout, more mods to survey. The name is **Super T45**, the armor set (extra armor bits); planned separately (owner, latest): a T-51 engineer set (servo arms wanted on one suit) and an X-01 utility set (stealth, jumping).

**Super T45, latest (2026-12-01, [`sets/notes.md`](sets/notes.md), replaces the layout above where they differ):** green super mutant look from rare early items; left arm gauntlet shield (less damage, 50% less explosive while blocking); +1 Strength per piece; faction disguise with the full suit. Nothing built. The console faction test passed (2026-12-01): disguise works, retaliation is weak. Removing it turns them hostile at once; one hit blows the cover (agreed). Test mod `PAX Super Test` (`fo4-pax` branch `feature/super-test`): the shield passed and its numbers are kept; the disguise script passed (companion hits untested). Next for Super T45: build the real pieces.

Engineer set (owner, 2026-11-29): self repair, and robot workbench arms on a scaled-down workbench rail as a collar (`repair-bot/notes.md`).

Engineer's story and the note hunt (PR #60, merged 2026-11-29; `collection/notes.md`, "Reconciled"): one pickup per recipe set in any order, the first also gives the master (base PAX) holotape. The pickups **must be visible**; tool case or bare holotape is a later thought (owner).

Scrappy balance (2026-12-01, merged): Machete and Sledgehammer recipes, each arm +10% unarmed, brick arm ignores 10% armor, bladed arm poisons, volley arc 30 degrees, first-person brick on the hand; the owner reports it looks good. Not separately reported: volley damage per blast with the arms.

## Open
Release and lore:
1. Which training options ship, beyond the helmet recipe?
2. Does Super T45 hold back the first release? (Assistant: release without it.) What is in it, and does it differ from the T-45 "kit-bashed" theme in [`common.md`](common.md)?
3. Final places for the tapes and the found helmet. For testing, all tapes go in Sanctuary and move later (owner, 2026-11-29). Raider tape suggestion: near Outpost Zimonja.
4. Is the hat needed after training?
5. Does a section tape gate anything besides recipes?
6. Engineer: his name, whose voice tells his fate (given to the Brotherhood: captivity, execution or the wasteland), his home's location, and what "boomer" meant.
7. Do notes replace the SPECIAL or perk cost, add to it, or stand in for research?
8. T-51: the engineer set (latest) against the military or Gunner theme near Quincy, with a Nuka-World T-51 later.

Raider set:
- Not reported in game: save and reload with the torso script, frame rate, the volley's 35 degree width, crafting the torso and the new arm recipes, helmet headlamp, wear rate, movement with the new junk.
- Backup recipes for the shoulder junk (clock, glove, dog bowl, lunchbox).
- The crafting warning (a holotape or the download page); the SPECIAL cost.
- Recipes in a `PAX` bench section instead of Utility (patch written, lore notes).
- `fo4-pax` `models/` still carries old claw and shield code inside files the live models use.

## Raider rules that hold
- Each recipe consumes the matching Raider piece, from the inventory or the workshop, and may take a legendary; the recipe description does not show.
- Durability over protection: Raider II protection, about 2.5 times its health (attachment notes). Tune in play.
- Blocking with the torso worn fires one fan of pellets and uses one shell.

## Areas
| Area | Notes |
|---|---|
| Later sets: Devil X-02, Quantum X-01, Nuka T-51; T-45 and T-60 re-think | [`sets/notes.md`](sets/notes.md) |
| Lore, holotapes, discovery, training hat | [`lore/notes.md`](lore/notes.md) |
| Perks, augments, SPECIAL costs | [`perks/notes.md`](perks/notes.md), [`perks/power-armor-durability.md`](perks/power-armor-durability.md) |
| Overclocks and overcharges | [`overclocks/notes.md`](overclocks/notes.md) |
| Attachments: Raider set, shields, claws | [`attachments/notes.md`](attachments/notes.md) (a dated log; paths in it to `test1/` and `scripts/nif/` are old) |
| Secondary weapons (grenade key, jetpack slot) | [`secondary-weapons/notes.md`](secondary-weapons/notes.md) |
| Repair bot (BARB1E) | [`repair-bot/notes.md`](repair-bot/notes.md) |
| Engineer story, note hunt, places for sets | [`collection/notes.md`](collection/notes.md) |

Shared: [`common.md`](common.md) (goal and rules); [`concept-spec.md`](concept-spec.md) is the unverified starting draft.

## Shared
- Round 2 proofs, no scripts, all passed in game: worn stat effects, suit-only perk (free sprint), suit-only lock prompt, crafting the shield from the super mutant gauntlet. Their code is in the archived builder.
- Test mods Addictol (keep unticked: saves crashed with it, Alexandria `fo4-testing`), its crash logger and Address Library are installed in MO2; PAX does not depend on them.
- A game exit with no crash report (2026-11-27) was SteamOS's low-memory guard (`earlyoom`). Close the browser before testing; restarting the Deck is very slow (owner).
- Compiling: `fo4-pax` `build/compile.sh`; background in Alexandria `fo4-papyrus` and `fo4-deck-mo2-setup`.

## Older attachment ideas (parked)
- Left arm shield (a T-45 option): "blocking looks great" on the T-60; position accepted for now. Shield types: which, bonuses, SPECIAL stat; does Tesla differ from the reflect legendary; drawback; re-entry, reload and other suits unchecked.
- Claws (ritual, officer, Assaultron) passed on the T-60 apart from crafting. Open: worn or built in, which suits, damage, SPECIAL stat, ingredients, effects. Unexplained: claws stacked in one slot until a restart.
- How many attachments should PAX have, beside the skills that cost SPECIAL?

## Perks
State: design notes only, plus the shared proofs. Suit Lockpick: any suit. Suit Intrusion: now a T-60 / X-01 helmet module. Slower armor wear is a SPECIAL-cost augment, floor about 25%; method untested. The durability note is Gemini, partly checked; two setting or keyword names were wrong.

Next: a test perk to see whether `Mod Incoming Limb Damage` slows power armor wear (not yet built).

Open:
1. Which SPECIAL stat each augment costs (proposed table, unconfirmed).
2. Prerequisites: Crushing Blows, Servo Control, Fire Suppression (on hold). Rank 2 requirements and the guard stance name.
3. Slower armor wear: which SPECIAL stat, how many ranks (suggested 75/50/25%), and what method?
4. In game: stat trade effects on owned perks, health and reload; durability note items 2 and 4.

## Overclocks
State: design notes only, nothing tested.

Next: build the detection test.

Open: does `WornHasKeyword` see a vanilla mod on a worn suit, and can both bracer arms be counted (in game)?

## Secondary weapons
State: idea only; the launcher takes the jetpack's slot (owner), themed to X-01 with sentry and Nuka launchers. Untested: firing it as a grenade type.

## Repair bot
State: design notes only (BARB1E, a repair follower). A repair option is wanted, including out of combat through dialogue (owner, 2026-11-27); repair kit and perk ideas recorded. Obtained by find and repair (owner). Dialogue tree with a Repair slot proposed. Player voice: reuse stock lines, to be picked later. Voice: Automatron bleep sets A, B or C. Follower and eyebot mods compared offline.

Next: test whether a script can read and repair a worn power armor piece's condition.

Open: can it repair in combat, threshold, kit restock rate and cap, bot or perk does the repair, where the wreck goes and what the repair costs, whether Repair shows while not active, player voice lines, which bleep set, whether it repairs while not active, whether the plain Automatron eyebot works as the body.

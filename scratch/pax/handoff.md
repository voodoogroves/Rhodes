# Handoff: pax
Updated: 2026-11-29, from Steam Deck (VS Code)

**Any other device (phone, iPad):** branch from `dev` and open the PR into `dev`.

## Next session
Continue the **Raider** set (owner). Start at [`attachments/notes.md`](attachments/notes.md), "Raider set, current", then the sections from "Helmet and shotguns" on.

Order (owner, 2026-11-29): **finish the helmet and shotgun harness** before adding pieces elsewhere.

1. **Helmet:** done in look (owner, in game 2026-11-29); save, headlamp and head turning not reported.
2. **Shotgun harness model:** done in look (owner, in game 2026-11-29, after the triple barrel roll).
3. **Block volley script:** compiling and block detection in power armor pass in game (2026-11-29). `PAX:VolleyProof` fires on block and tracks shells (in game, 2026-11-29); one blast per shell with the blast sound found (in game); script shots do not spread, so a 45 degree spread from firing points awaits a test (notes, "Volley spread from firing points"); then running without a console command. The scripts are on `fo4-pax` PR #3.

**Raider balance, durability over protection** (owner idea, 2026-11-28; adopted for all six pieces 2026-11-29; new values show in game, wear not yet judged). Scrappy pieces would protect like Raider II and instead be very durable: more junk, not more armor. Numbers in the notes, "Durability over protection on the whole set". The owner notes lower armor will make pieces wear faster; tune the values in play.

Work on one area per session: read this file, [`common.md`](common.md), then that area's notes. Rewrite only that area's parts here. A final packaging session brings the areas together.

| Area | Notes |
|---|---|
| Perks, augments, SPECIAL costs | [`perks/notes.md`](perks/notes.md), [`perks/power-armor-durability.md`](perks/power-armor-durability.md) |
| Overclocks and overcharges | [`overclocks/notes.md`](overclocks/notes.md) |
| Attachments: shields, claws, blades | [`attachments/notes.md`](attachments/notes.md) |
| Secondary weapons (grenade key, jetpack slot) | [`secondary-weapons/notes.md`](secondary-weapons/notes.md) |
| Repair bot (BARB1E) | [`repair-bot/notes.md`](repair-bot/notes.md) |

Shared: [`concept-spec.md`](concept-spec.md) is the unverified starting draft. `fo4-pax` has only a README and `CLAUDE.md` (`types: [fo4-mod]`). Test plugin for all areas: `test1/build_test1.py`, installed on the Deck as MO2 mod "PAX Test 1" (it holds attachment items and two perk proofs).

## Shared
- Round 2 proofs, no scripts, all passed in game: worn stat effects, suit-only perk (free sprint), suit-only lock prompt, crafting the shield from the super mutant gauntlet.
- Test mods Addictol (keep unticked, see Attachments), its crash logger and Address Library are installed in MO2; PAX does not depend on them.
- A game exit on entering Sanctuary (2026-11-27) with no crash report was SteamOS's low-memory guard (`earlyoom` in the system journal: swap full, other apps open). Close the browser before testing; restarting the Deck is very slow (owner), so only suggest it if swap is nearly full.
- Creation Kit (Steam app 1946160) is installed on the Deck (seen 2026-11-28, not yet run by us): `Fallout 4/Papyrus Compiler/PapyrusCompiler.exe`, base script sources still zipped in `Data/Scripts/Source/Base/Base.zip`; loose sources beside it include F4SE's. Back up `Data/Scripts` before touching it.
- Open: v1 scope.

## Attachments
State:
- **Raider:** six crafted "Scrappy" pieces (torso, two legs, bladed right arm, brick left arm; helmet added 2026-11-29) show in game, the first five passed 2026-11-28, with their junk models, stats, arm effects and first-person arm models. Test plugin "PAX Test 1" holds them. Each recipe consumes the matching Raider piece, from the inventory or the workshop, and may take a legendary; the recipe description does not show, so the warning goes on a holotape or the download page (owner).
- **Block volley (owner):** shotguns built into the torso fire one low-damage blast (owner, 2026-11-29; was 2 to 4) when the wearer blocks, ideally using shotgun shells; the jetpack slot stays free. Assistant recommendation: script route (cooldown, ammo); a script sees a block in power armor (in game, 2026-11-29), firing is untested. Power armor blocks only with fists or melee drawn (not checked in game).
- **Helmet (owner):** the ONE WAY sign (brahmin skull dropped, 2026-11-29). Built; looks good in game (2026-11-29).
- Superseded for Raider: the station arm-swap (not offered at the station), the twin-blade claw, the back shotgun rack.
- Keep Addictol unticked: saves crashed with it on (Alexandria `fo4-testing`).
- Left arm shield (now a T-45 option): shows and "blocking looks great" on the T-60 (in game). Position accepted for now.
- Worn test claws (ritual, officer, Assaultron) remain in the test plugin; passed on the T-60 apart from crafting. Officer and Assaultron recipes noted; Tesla ideas for T-60. Unexplained glitch: claws stacked in one slot until a restart.

Open:
1. Shields follow the claw research and cost rule (decided). Is there an offset or drawback?
2. How many attachments should PAX have, beside the skills that cost SPECIAL?
3. Claws: worn item or built into the arm, which suits get which, damage amounts, drawback, SPECIAL stat for research, one-off ingredient items, whether bash triggers fire or shock, ambient effects always on or only when drawn.
6. Tesla shield: how it differs from the legendary reflect effect.
4. Shield types: which, their bonuses, which SPECIAL stat.
5. In game: shield across re-entry, save and reload; shield fit on other suits.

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

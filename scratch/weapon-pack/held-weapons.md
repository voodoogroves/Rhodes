# Held weapons for power armor wearers

Consolidated 2026-12-26 from the PAX notes, the weapon pack handoff, Alexandria and past chats. This is the one place for held weapons until the pack has a repo. Nothing here is built.

**Scope (owner, 2026-12-26): held weapons are definitely not in the initial PAX.** They sit in this separate pack (owner, 2026-12-24): each mod works without the other. Grenades are in [`handoff.md`](handoff.md). Weapons mounted on the suit stay in fo4-pax `docs/secondary-weapons/notes.md`.

Updated 2026-12-28 from the phone: the pata and the punch gun.

Tags: *(in game)* played; *(read)* read from game or mod files; *(untested)*; *(proposed)* the assistant's idea, not agreed.

## Test result (owner, 2026-12-26)

**Route A works: WaFists' Deathclaw Gauntlet blocks like unarmed in the suit** *(in game)*. Its Chain Fist does not. The gauntlet also works outside power armor. A plain machete and Sledgehammer parry with the right arm, even with `CanUnarmedBlockKeyword` added *(in game)*.

- **The gauntlet's recipe** *(read)*: vanilla's `DeathclawGauntlet` `000D8576`, same models, same keywords; the one gameplay change is `DNAM` byte 54 (animation type), 0 to 1. The rest is names and description. No script and no suit check.
- **The Chain Fist is a mix** *(read)*: Power Fist model, the Ripper's keywords and the unarmed ones together, and no `CanUnarmedBlockKeyword` `00230326`. So its result does not say which of the two spoils the block.
- `CanUnarmedBlockKeyword` is on vanilla's fist weapons and is an engine default object (`KeywordCanUnarmedBlock_DO` `0023032F`) *(read)*. **Cheap test for route B:** add it alone to a plain machete and look at the block. **It does not work** *(in game, 2026-12-26)*: still a right-arm parry.
- **Models** *(read)*: gauntlet, machete and Assaultron Blade are all rigid models under one `WEAPON` node, so a blade can use the gauntlet's records, but it must be moved from the grip to the forearm. The Shishkebab adds flames, a light and a behavior file (`ShishkebabFX`).
- **Order** *(proposed)*: Assaultron Blade first, Shishkebab second.

## The goal: a left-arm block

**Owner (2026-12-26):** punching in power armor blocks with the **left arm up**. A baton or machete does more of a right-arm parry. These weapons should block with the left arm. The owner thinks WaFists gets this by accident: marked one-handed, but using the unarmed animations.

**Why, and how far (owner, 2026-12-26):** third person is enough, because that is when you really see the shield. The left-arm block puts the suit's shield arm in front. In PAX that means Bulwark's and Super T-45's shields, Aegis's ram plate and Pharos's shutters. First person is out of scope.

**That fits what we know.** Two separate settings are involved: the animation type (WaFists changes it to one-handed) and the keywords (WaFists keeps unarmed). A vanilla sword carries its own animation keyword, `Anims1hmWeapon` *(read)*. If the keyword picks the animations and the type only lets the suit equip it, the owner is right *(untested)*.

**Two ways to get it**

| | A. Fist trick | B. Our own mix |
|---|---|---|
| How | One-handed type, unarmed keywords, as WaFists | Our own animation keyword: normal swings, unarmed block |
| Block | Left arm, if the owner is right | Left arm |
| Swing | Punches | Normal weapon swings |
| Suits | Arm blades | Mace, axe, wrench |
| Work | Small: records only | Bigger: animation setup in the Creation Kit |

B is *(proposed, untested)*. The Creation Kit wiki says animation file names are fixed but their folders can change, and that an "additive" race adds data without editing the original (https://falloutck.uesp.net/wiki/Subgraphs), so `PowerArmorRace` could stay untouched. Unknown: whether the unarmed block blends cleanly with the weapon swings.

### Two-handed weapons in the suit

**Owner (2026-12-26):** in third person, power armor swings two-handed weapons in one hand, at medium speed, and many power armor players use that. Player posts and two mod pages agree *(web, not tested here)*:

- **Third person:** every melee weapon uses the same swing animations (Nexus 69751), so a two-hander leaves the left arm free. This replaces the earlier worry that it would have to let go of the grip.
- **First person:** two-handers stay two-handed and slow. Nexus 43798 gives them the one-handed animation there too, so that has been done.

**What it means:**
- Third person may need only one block change for mace, axe and wrench alike *(inferred)*. It is worth confirming that the block is shared, not only the swings.
- It must hang on our own keyword. Changing the shared animations would change every melee weapon in the suit.
- First person would be the harder half for a two-hander, and is out of scope.
- **Balance:** a "slow" weapon's damage already lands at medium speed in third person. So slow speed is no real cost there: set damage as if the weapon were medium, with the vanilla Super Sledge as the baseline.

## The weapons

| Weapon | Owner's idea | Base | State |
|---|---|---|---|
| **Arm blades** | Blades that count as fists, so the suit keeps the unarmed block (2026-12-19) | New fist weapon records | Method known from another mod, one test first |
| **Very large wrench** | A very large wrench; Sledgehammer or Pipe Wrench, either works (2026-12-24) | Workbench mod on one of those | Method untested; either base (owner, again 2026-12-26). Sledgehammer first *(proposed)* |
| **Punch gun** | A fist weapon loaded with shotgun shells (2026-12-28) | Not chosen | Idea, below |
| **Mace and axe** | Both, maybe (2026-12-26) | Not chosen; one- or two-handed both possible | A name only |

## Arm blades

**Why a held weapon.** With a melee weapon in hand, the suit blocks with that weapon. Empty hands give the unarmed block, which the owner likes. Worn blades do not change that, so the blades have to be a fist weapon themselves.

**How.** The WaFists mod (Nexus 25358) makes fist weapons work in the suit with new weapon records: animation type 1 (one-handed sword) instead of 0 (hand to hand), unarmed keywords kept *(read; that this is the cause is inferred)*.

**The catch, test first.** See "The goal" above: does type 1 with unarmed keywords block with the left arm?

**Already learned from the worn claws (November).** That was a different approach: always on, raising punch damage. PAX's worn blades today are looks only. These carry over as looks and recipes:

| Blade | Look the owner liked | Recipe idea |
|---|---|---|
| Ritual (sacrificial machete) | Angled, two straps with bolt heads; rough and welded-on *(in game)* | Kremvh's Tooth's blade: fit another blade at the workbench and its loose mod is left over *(in game)*; crafting from it not tried |
| Officer (electric) | Two flat blades, coil and wires; length right *(in game)* | 2 Chinese Officer Swords, plus twice the electrified mod's materials |
| Assaultron | Three parallel blades, edge down; a rounded robot-like housing later | 3 Assaultron Blades (owner), which are rare: no vendor found *(read)* |
| Shishkebab | Two angled blades | Not worked out; flames are the main risk |
| Officer blades in two laser pistol bodies | "Silly and dangerous", mockup only | Not worked out |

- Blade tips should land between the start and end of the fingers (near 45 along the forearm).
- Fire and shock on hit were wanted on the Shishkebab and electric ones; neither was built.
- Owner's recipe rule for the claws: ask for the base weapons and charge the materials, no "build a mod and strip it" step. Kremvh's Tooth is the exception the owner chose.
- The claws were to cost a SPECIAL point for research. Whether that applies to a held weapon is open.
- The claw models are positioned on the forearm bone as worn parts. A held weapon needs its own model setup, and a first-person view, which the worn claws never had.

### What each blade does (2026-12-26, late)

- **Assaultron blades: like the puncturing power fist (owner).** All physical, ignores armor.
- **Shishkebab: like the heating coil power fist (owner).** Part physical, part fire.
- **Puncturing is the better power fist mod (owner)**, for the armor penetration. It is 15% *(read)*.
- **Hydraulic Bracers must not add to these weapons (owner):** far too strong. So the puncher suits stay best with bare fists, and other suits get a punching weapon *(proposed)*.
- **Starting numbers *(proposed)*:** Assaultron 35 damage and 15% penetration; Shishkebab 20 physical and 20 fire, with no extra burn. One trick a weapon.
- Officer blades as shock and the ritual blade as bleed were offered; not answered.

| Vanilla *(web)* | Base damage | Speed |
|---|---|---|
| Super Sledge | 40 | Slow |
| Deathclaw Gauntlet | 25 | Medium |
| Sledgehammer | 23 | Slow |
| Power Fist | 20 | Medium |
| Baseball Bat | 16 | Slow |

- The Super Sledge is the baseline (owner), not the ceiling: with Nuka-World's mods, bats and sledgehammers beat it *(web)*.
- In third person in the suit, fists lose their speed advantage, since everything swings at medium.
- The gauntlet's extra claw adds damage and a chance to disarm; no stagger or bleed listed *(web)*.
- Sources disagree on modded damage. Read the real numbers on the Deck.

### The Assaultron blade as a pata (2026-12-28)

**Owner:** wants a holotape for the Assaultron blade gauntlet. The **pata** (or **dandpatta**) "looks great" as a name and model for it; still thinking about it. A blade on the back of the wrist does not seem practical.

- **What it is:** an Indian sword built into a steel gauntlet. The hand holds a grip inside, the cuff braces the forearm, and the blade runs on in line with the fist *(web: [Wikipedia](https://en.wikipedia.org/wiki/Pata_(sword)), [Met Museum](https://www.metmuseum.org/art/collection/search/24325))*.
- **Look *(proposed)*:** the blade in line with the fist, one solid gauntlet round the hand, not a blade on top of the arm. This differs from the three parallel blades in the table above; the owner has not picked.
- **Name *(proposed)*:** "Pata" on the weapon, "dandpatta" on the tape. "Death Tooth" for a special version or the tape's title: the Met gives it as the meaning of jamadhar, another name for the katar punch dagger *(web: [Met Museum](https://metmuseum.org/en/art/collection/search/31505))*.
- **The tape *(proposed)*:** belongs to this pack with its own unlock, and does not count toward PAX's five finds. Near the Fort Hagen satellite array, whose boss chest holds an Assaultron Blade *(read)*. **Not answered by the owner:** this pack, or PAX?

Full claw history, with record ids: fo4-pax `docs/attachments/notes.md`.

## The punch gun (2026-12-28)

**Owner:** remembers one in New Vegas that you loaded with shotgun shells; agreed to note the idea.

- **In the games *(from memory, not checked)*:** New Vegas's Ballistic Fist, a glove with a shotgun built in. It used no ammo. Fallout 4 has none; look on Nexus for other people's first.
- **The real one:** the US Navy's Sedgley glove gun, or Hand Firing Mechanism Mk 2, from World War II: one .38 round on the back of a work glove, fired by punching *(web: [Forgotten Weapons](https://www.forgottenweapons.com/sedgley-glove-gun/))*.

All *(proposed)*, nothing tested:
- One or two real shells, fired only on a power attack, then a reload. Normal punches stay ordinary.
- Names: Mark 2, or Seabee.
- **Its tape:** in a crate with the invented company's name, on the street outside Pax's office in Boston. The office is a PAX idea (fo4-pax `docs/collection/office.md`); the crate is placed by this pack, so it works without PAX.
- **The hard part:** the game may not let a fist weapon load ammo. Simpler: a script takes a shell from your inventory on each power attack. Test that first.
- Check the damage together with PAX's Scrappy, whose torso fires shotguns on a block or bash.

## The very large wrench

Sapper's tool bonus goes by a list of exact weapons, matched by record, so mods and renaming do not matter. A new weapon would miss the bonus. A workbench mod on a listed weapon should keep it, with nothing linking the two mods *(untested; the list condition itself is also unproven)*.

- **Sledgehammer:** two-handed, already swung in one hand in third person, and the right size for something giant. On the list. First choice *(proposed)*.
- **Pipe Wrench:** one-handed in both views, On the list.
- As a workbench mod, the wrench would have to swap the animation keyword on a vanilla weapon *(untested)*.
- Super Sledge is **off** the list (owner: strong enough already). Do not base it there.

## Mace and axe

Owner (2026-12-26): both, maybe. To settle: one-handed or two-handed, vanilla base or new weapon, and what each does that a Super Sledge does not.

## How they meet the PAX suits

Loosely coupled: the suit's bonus applies by weapon type, and neither mod names the other. From the PAX sheets; the pairings themselves are untested.

| PAX piece | Arm blades (unarmed) | Wrench, mace, axe (melee) |
|---|---|---|
| Hydraulic or Optimized Bracers | Hydraulic must not add (owner); check whether it does | No, as far as known |
| Pack Pouncer and Scrappy helmets (punches bleed) | Expected, if the blades keep the unarmed keyword | No |
| Crushing Blows training (ignore 10% armor) | Yes | Yes |
| Berserker war cry (+10% melee damage) | To check: "melee" misses fists unless unarmed is added | Yes |
| Sapper tool bonus | No | Wrench only |
| Aegis ram plate (blocking a melee hit) | Yes | Yes |

**Watch power creep:** arm blades could stack bracers, bleed, training and their own effect. On-hit bleed or poison is strongest on fast weapons, since every hit adds one, so keep the blades at medium speed *(proposed)*.

## Building facts that carry over

- A weapon's own enchantment field and weapon-level stats did nothing; effects have to arrive through a **weapon mod** *(in game)*.
- On-hit effects need no script (the Scrappy arms' bleed and poison worked) *(in game)*.
- "Melee" perks name one-handed and two-handed only. Unarmed needs its own condition *(in game)*.

## First test *(proposed)*

With a WaFists gauntlet, also check the damage with and without Hydraulic Bracers, by hitting something and not only by the Pip-Boy.

In the suit, block with each in third person:

1. Wear a shield arm (Bulwark or Super T-45). Bare fists, a machete and a Sledgehammer. Do the machete and Sledgehammer block the same way in third person?
2. **WaFists' Deathclaw Gauntlet**, if still installed. Left arm up means route A works, with nothing to build. (Needs Far Harbor.)
3. If it does not, a throwaway plugin with our own fist weapon, changing one setting at a time.

Then try route B on one plain one-handed weapon before making any models.

## Settled (owner, 2026-12-26)

- Mace and axe: both, maybe, plus the giant wrench (one- or two-handed, either).
- Left-arm block: third person only.
- Outside power armor: no preference. Fine if they work, fine if not.
- Guns: no point in suit-mounted ones without a good way to fire them. Handheld ones: [`pipe-guns.md`](../pipe-weapons/pipe-guns.md) (2026-12-27).

## Open questions

1. Which arm blade comes first? Assaultron is proposed: plain metal, no flames.
2. One upgradeable arm blade with swappable blades, or a separate weapon for each?
3. The Assaultron blade: one pata blade, or three parallel ones? And is its tape in this pack or in PAX?
4. Does a held weapon cost a SPECIAL point, or only items and perks?

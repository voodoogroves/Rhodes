# Held weapons for power armor wearers

Consolidated 2026-12-26 from the PAX notes, the weapon pack handoff, Alexandria and past chats. This is the one place for held weapons until the pack has a repo. Nothing here is built.

**Scope (owner, 2026-12-26): held weapons are definitely not in the initial PAX.** They sit in this separate pack (owner, 2026-12-24): each mod works without the other. Grenades are in [`handoff.md`](handoff.md). Weapons mounted on the suit stay in fo4-pax `docs/secondary-weapons/notes.md`.

Tags: *(in game)* played; *(read)* read from game or mod files; *(untested)*; *(proposed)* the assistant's idea, not agreed.

## The weapons

| Weapon | Owner's idea | Base | State |
|---|---|---|---|
| **Arm blades** | Blades that count as fists, so the suit keeps the unarmed block (2026-12-19) | New fist weapon records | Method known from another mod, one test first |
| **Very large wrench** | A very large wrench; Sledgehammer or Pipe Wrench, either works (2026-12-24) | Workbench mod on one of those | Method untested; Sledgehammer first *(proposed)* |
| **Mace and/or axe** | One or both (2026-12-24) | Not chosen | A name only |

## Arm blades

**Why a held weapon.** With a melee weapon in hand, the suit blocks with that weapon. Empty hands give the unarmed block, which the owner likes. Worn blades do not change that, so the blades have to be a fist weapon themselves.

**How.** The WaFists mod (Nexus 25358) makes fist weapons work in the suit with new weapon records: animation type 1 (one-handed sword) instead of 0 (hand to hand), unarmed keywords kept *(read; that this is the cause is inferred)*.

**The catch, test first.** Type 1 may bring back the one-handed block, which defeats the purpose. Find out which type both equips in the suit and blocks like fists *(untested)*.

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

Full claw history, with record ids: fo4-pax `docs/attachments/notes.md`.

## The very large wrench

Sapper's tool bonus goes by a list of exact weapons, matched by record, so mods and renaming do not matter. A new weapon would miss the bonus. A workbench mod on a listed weapon should keep it, with nothing linking the two mods *(untested; the list condition itself is also unproven)*.

- **Sledgehammer:** two-handed, suits something very large. On the list.
- **Pipe Wrench:** one-handed, the natural upgrade. On the list.
- Super Sledge is **off** the list (owner: strong enough already). Do not base it there.

## Mace and axe

No notes beyond the wish. To settle: one or both, one-handed or two-handed, vanilla base or new weapon, and what each does that a Super Sledge does not.

## How they meet the PAX suits

Loosely coupled: the suit's bonus applies by weapon type, and neither mod names the other. From the PAX sheets; the pairings themselves are untested.

| PAX piece | Arm blades (unarmed) | Wrench, mace, axe (melee) |
|---|---|---|
| Hydraulic or Optimized Bracers | To check: vanilla unarmed bonus | No, as far as known |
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

## First test

One throwaway plugin with two fist weapons from the same vanilla model, animation types 0 and 1. In the suit: does each equip, and which block does it show? It decides whether arm blades are possible as imagined. *(proposed)*

## Open questions

1. A mace, an axe, or both?
2. Power armor only, or usable outside the suit too?
3. Which arm blade comes first?
4. One upgradeable arm blade with swappable blades, or a separate weapon for each?
5. Does a held weapon cost a SPECIAL point, or only items and perks?
6. Any guns or heavy weapons? None are in the notes.

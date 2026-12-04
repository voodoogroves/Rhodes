# Frame tiers: the Armor slot (draft, for the owner to edit)

One frame (the **Assault Frame**), one **Armor** slot. Each option below is a mod: it swaps the frame's look, adds resistances, adds static effects and has a cost. Edit anything; leave `?` where undecided. The build will read the **ladder** and **rough frames** tables, so keep their header rows and column order (the last two columns are reference only).

How the numbers work: the bare frame is **10 / 10 / 5** (damage / energy / radiation). Resistances in the **DR / ER / RR** columns are the **totals you see in the Pip-Boy** with that option installed (the build subtracts the frame's own 10 / 10 / 5). Lining mods (Chest, both Arms, both Legs) and paint stack on top and are not in this table. Assaultrons are immune to radiation, so RR is yours to set.

Status: **built** = the look exists in the plugin and works in game; **model** = the look exists, the option does not; **new** = not built yet.

**Workbench columns** (reference, added 2026-12-04): what the same pieces give when installed from the Automatron robot workbench, summed over the six pieces we use (front, rear, two arms, two legs). Source data and the per-piece numbers are in the next sections. The robot's numbers are on the robot's scale; yours are on the player's.

## Ladder

| Tier | Option | Look | Role | DR | ER | RR | Static effects (target: tier 3 has about 5, tier 2 about 3, tier 1 has 1 to 2) | Craft level | Materials | Status | Workbench DR / ER (6 pieces) | Workbench effects | Carry weight (a cost must buy something: see the trade-off notes) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | Unarmored | bare frame (no Armor mod) | the base | 10 | 10 | 5 | none | free (console / found) | none | built | none | none | none |
| 1 | Armored | the factory plates (today's "Stealth" look) | basic armor | 71 | 71 | 22 | ? | 15? | ? | built | 24 / 12 (factory plates, 4 / 2 each) | none | ? |
| 2 | Actuated | lean back pack, shoulder pads, leg panels | light and mobile | 120 | 120 | 35 | ? | 15? | ? | built | 96 / 96 (16 each) | more melee damage, more carry weight, a little faster legs | ? |
| 2 | Invader | same look as Armored | entry stealth | ? | ? | ? | Chameleon (legendary: 20%, only while sneaking and standing still); ? | 25? | ? | model | n/a (our own) | n/a | ? |
| 2 | Merciless | ribbed shoulders, boxy tank back (a rough frame) | rough, mid | ? | ? | ? | ? | 25? | ? | built (look only) | see rough table | see rough table | ? |
| 3 | Hydraulic | pistons, hoses, motor discs | brute and mobility | 200 | 200 | 75 | built: Strength +2, Endurance +2, higher jumps, no falling damage; ? to add | 40? | ? | built | 150 / 150 (175 / 175 with the waist, 25 each) | chance to stagger melee targets, more melee damage, more carry weight | ? |
| 3 | Voltaic | coils, discs, big back unit, electric glow | ? (energy / tech?) | ? | ? | ? | ? | 40? | ? | built (look and glow, no option yet) | 120 / 120 (20 each) | melee also deals energy damage, more melee damage, more carry weight | ? |
| 3 | Infiltrator | same look as Armored | top-tier stealth | ? | ? | ? | the Chinese suit's stealth (Chameleon 50% while sneaking, moving or still, needs AP above 1; drains 2 AP only while sneaking and moving); ? | 40? | ? | new | n/a (our own) | n/a | ? |

## Rough frames (the Rust Devils kits and mash-ups)

Proposed placements from our chat; change freely. Include = yes / maybe / no. The workbench columns are the sum over the six pieces each kit uses (tier numbers are the Wasteland plate tiers: 01 Primal ... 10 Warmonger).

| Frame | Look | Tier | Include | Role | Notes | Workbench DR (ER is 0) | Workbench effects | Carry weight (a cost must buy something: see the trade-off notes) |
|---|---|---|---|---|---|---|---|---|
| Fury | your mash-up: Gorgon legs, Merciless arms plus the Raider cap, a close spiked front, the fan back pulled in | 3 | yes | ? | the favourite | 74 | melee targets bleed (front, rear, legs) and are irradiated (arms) | ? |
| Warmonger | spikes, wide back drum, long wrapped legs | 3 | yes | ? | back is large | 84 | bleed (front, arms, legs) and irradiated (rear) | ? |
| Merciless | ribbed shoulders, boxy tank back | 2 | yes (added at your word: "someone may want it") | ? | sticks out too far on a person | 78 | bleed (front, legs) and irradiated (rear, arms) | ? |
| Gorgon | the Gorgon kit: wide spiked fan back, heavy arms and legs | 2 | maybe | ? | the widest back (110 across): clipping | 80 | bleed (front, rear, left arm, legs) and irradiated (right arm) | ? |
| Primal | flat shield plates, leg cages | 2 | yes | ? | cleanest and smallest; the forearm look you liked | 30 | none | ? |
| Devil | scrap-raider patchwork, Primal's flat back | 2 | yes | ? | asymmetric | 43 | bleed (front, rear) and poisoned (right arm) | ? |
| Raider | symmetric mix: narrow back, short shoulder caps, heavy shins | 1 | yes | ? | front and back stick out a little | 49 | poisoned (rear) | ? |

## Source: the robot workbench mods, per piece

Read from `DLCRobot.esm` (2026-12-04). Each Automatron armor mod carries its numbers as enchantments, so these are exact. **DR / ER are per piece**; a full robot adds them up over all its pieces.

| Set | Pieces it has | DR | ER | Other effects (per piece unless said) |
|---|---|---|---|---|
| Factory plates (Standard) | front, rear, arms, legs, head | 4 | 2 | none (the hardened head gives 8 / 4) |
| Actuated frame (Construction 01) | front, rear, arms, legs | 16 | 16 | arms: more melee damage; front, rear, legs: more carry weight; legs: faster movement |
| Voltaic frame (Construction 09) | front, rear, arms, legs | 20 | 20 | melee also deals energy damage (all four kinds of piece); arms: more melee damage; front, rear, legs: more carry weight |
| Hydraulic frame (Construction 10) | front, rear, waist, arms, legs, head, hands | 25 | 25 | front: chance to stagger melee targets; arms: more melee damage; rear, waist, legs: more carry weight |
| Primal plates (Wasteland 01) | front, rear, waist, arms, legs, hands, head (Hag Helm) | 5 | 0 | all but the helm: less carry weight |
| Grim (02) | arms, legs, head | 6 | 0 | less carry weight |
| Cruel Spiked (03) | front, rear, arms | 7 | 0 | melee targets bleed; less carry weight |
| Wicked (04) | front (spiked), rear and arms (noxious) | 8 | 0 | front: bleed; rear, arms: melee targets are poisoned |
| Sinister (05) | front, rear, arms, legs, head (Gorgon Helm) | 9 | 0 | less carry weight (the helm boosts the head laser) |
| Savage (06) | rear, arms, legs | 10 | 0 | less carry weight |
| Brutal (07) | rear (spiked), arms | 11 | 0 | rear: bleed; less carry weight |
| Barbaric (08) | front (toxic), rear (serrated), arms (spiked) | 12 | 0 | front: melee targets are irradiated; rear, arms: bleed |
| Merciless (09) | front (serrated), rear (toxic), arms (toxic), legs (serrated) | 13 | 0 | serrated: bleed; toxic: melee targets are irradiated |
| Warmonger (10) | front (serrated), rear (toxic), arms (serrated), legs (serrated); hands | 14 | 0 | serrated: bleed; toxic: irradiated |

Sums for the frames we use (the numbers in the Workbench columns above): Actuated 6 x 16 = 96; Voltaic 6 x 20 = 120; Hydraulic 6 x 25 = 150, or 175 with its waist ring; factory plates 6 x 4 = 24 DR and 6 x 2 = 12 ER; a Wasteland kit is the sum of its tier numbers (Warmonger 6 x 14 = 84, Merciless 6 x 13 = 78, Primal 6 x 5 = 30).

## Source: the "magical" effects the robot mods carry

The game's own wording is "melee **targets** bleed / are poisoned / are irradiated": these are effects your melee attacks put on what you hit, not damage reflected onto attackers. **Unverified for a player wearing them**: they are written for robots (they set a robot-only value that its weapons read), so a player version may need our own implementation or a test. Tell me which you want and I will check each.

| Effect | What the game says | Where it appears | Notes |
|---|---|---|---|
| Melee targets bleed | spiked and serrated plates | Cruel Spiked, Wicked front, Brutal rear, Barbaric arms and rear, Merciless front and legs, Warmonger front, arms and legs | the commonest one |
| Melee targets are poisoned | noxious plates | Wicked rear and arms | |
| Melee targets are irradiated | toxic plates | Barbaric front, Merciless rear and arms, Warmonger rear | radiation damage to the target (the wearer is unaffected) |
| Melee also deals energy damage | Voltaic | every Voltaic piece | energy damage added to melee hits |
| More melee damage | Actuated, Voltaic, Hydraulic arms | arms | small: about 5 to 10 percent per effect |
| Chance to stagger melee targets | Hydraulic front | the front piece | |
| More carry weight | frames | Actuated (20 per piece on front, rear, legs), Voltaic (20), Hydraulic (10) | |
| Less carry weight | Wasteland plates | 20 per piece on most plates | a real cost for the robot: about 120 over six pieces; probably not for the player |
| Faster movement | Actuated legs | 5 percent | |
| Head laser bonus | Gorgon Helm | head piece only | not used (no helms) |

## Effect menu (vanilla legendary armor effects we can reuse as they are)

Pick from these for the "Static effects" column. They are the game's own enchantments, so they behave as players know. "Built" means the effect is already in our plugin.

| Effect | What it does (paraphrased) |
|---|---|
| Chameleon | harder to detect while sneaking and standing still (built: used by Invader) |
| Titan's | 15% less damage while standing still |
| Cavalier's | 15% less damage while blocking or sprinting |
| Martyr's | slows time in combat at 20% health or less |
| Punishing | reflects 10% of melee damage back (this is the only "reflect" effect) |
| Bolstering | more energy and damage resistance the lower your health (up to +35) |
| Freefall | no falling damage (built: part of Hydraulic) |
| Acrobat's | half falling damage |
| Sprinter's | 10% faster movement |
| Powered | faster action point refresh |
| VATS Enhanced | 10% cheaper VATS |
| Fortifying | +1 Strength and Endurance (Hydraulic has +2 of each built in) |
| Cunning | +1 Agility and Perception |
| Sharp | +1 Charisma and Intelligence |
| Lucky | +2 Luck |
| Duelist's | 10% chance to disarm a melee attacker |
| Safecracker's | bigger lockpicking sweet spot |
| Poisoner's | +25 poison resistance |
| Hunter's / Exterminator's / Ghoul Slayer's / Assassin's / Troubleshooter's / Mutant Slayer's | 15% less damage from animals / bugs and Mirelurks / ghouls / humans / robots / Super Mutants |

Other effect pieces we have or can build:
- Hydraulic's jump assist (higher jumps) and a falling damage shield: built.
- The Chinese suit's stealth (above): new, written from vanilla's own effect records, no script.
- The robot workbench effects in the previous section (melee bleed, poison, irradiate, energy, stagger, more melee damage).
- Anything the vanilla metal armor linings give (those are the lining slots, not this table).

## Notes and open decisions

- **Same-look options:** Armored, Invader and Infiltrator share one model; Hydraulic, Voltaic and Actuated each have their own. The rough frames each have their own.
- **No overlap rule:** an Armor option must not carry an effect that a lining slot also offers. The Hydraulic option has falling damage, so the leg linings leave out Reduced Falling Damage. Check the same for any new effect you add.
- **Count to decide:** with the ladder above and the rough frames marked yes or maybe, the Armor slot has about 13 options. Cutting some keeps the workbench list short.
- **Voltaic's role** and the three tier-3 roles: Hydraulic is the brute, Infiltrator is the ghost, Voltaic is open (its workbench identity is energy damage, which suggests an energy / tech role).
- **Scale (your guide):** Hydraulic was 225 when it had a head frame; without the head it is **200** by your guide (the robot gives 25 per piece: eight pieces with the head is 200; our seven pieces with the waist ring is 175). The same guide, per piece times eight, would give Voltaic 160, Actuated 128 and the factory plates 32 / 16 (we have Actuated at 120 and Armored at 71 for now). Pick any of these, or your own: the Ladder columns are the ones the build uses.
- **Carry weight is a trade, not a penalty (your rule, 2026-12-04):** a frame may *reduce* carry weight if it gets something for it: more armor or another effect. For example the spiked plates cost carry weight and buy **Punishing** (reflect melee damage). The robot's own plates take 20 carry weight per piece (about 120 over six); that is a vanilla enchantment (`ReduceCarryWeight20`) we can reuse at any size, once per frame instead of per piece. Fill the "Carry weight" column with how much each frame costs and what it buys.

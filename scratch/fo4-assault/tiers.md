# Frame tiers: the Armor slot (draft, for the owner to edit)

One frame (the **Assault Frame**), one **Armor** slot. Each option below is a mod: it swaps the frame's look, adds resistances, adds static effects and has a cost. **Poison resistance is on the frame itself** (your call, 2026-12-04): every row has it, so it is not listed per option. Edit anything; leave `?` where undecided. The build will read **the spec table** (every option on one table), so keep its header row and column order.

How the numbers work: the bare frame is **10 / 10 / 5** (damage / energy / radiation). Resistances in the **DR / ER / RR** columns are the **totals you see in the Pip-Boy** with that option installed (the build subtracts the frame's own 10 / 10 / 5). Lining mods (Chest, both Arms, both Legs) and paint stack on top and are not in this table. Assaultrons are immune to radiation, so RR is yours to set.

## The spec: every Armor option on one table

One row per option. DR / ER / RR are the Pip-Boy totals with that option installed (the build subtracts the frame's own 10 / 10 / 5). **Lean** is offense or defense. **Gate** is the two perks and the level they imply (perk rank levels: Armorer 1 / 2 / 3 / 4 = level 1 / 13 / 25 / 39; Science 1 to 4 = 1 / 17 / 28 / 41; Blacksmith 1 to 3 = 1 / 16 / 29; Robotics Expert 1 to 3 = 1 / 19 / 44). **Materials** are the robot workbench's recipes summed over the frame's pieces (front, rear, arms, legs, and the waist where it has one). Status: **built** = look and option exist in the plugin; **model** = the look exists, the option does not; **look** = look only; **new** = not built. Include is for the rough frames.

| Tier | Option | Look | Role | Lean | DR | ER | RR | Static effects | Carry weight | Gate (perks, level) | Materials (total) | Include | Status |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | Unarmored | bare frame (no Armor mod) | the base | none | 10 | 10 | 60 | none (poison resistance is on the frame) | none | free (console / found) | none | yes | built |
| 1 | Armored | the factory plates | basic armor | defense | 71 | 71 | 60 | Bolstering (more resistance as your health falls), Troubleshooter's (15% less damage from robots) | ? | Armorer 1 + Science 1 (1) | 12 steel, 12 rubber, 12 ceramic, 6 adhesive (42) | yes | built |
| 1 | Grim | symmetric mix: narrow back, short shoulder caps, heavy shins | scrap brawler | a little offense | 54 | 54 | 60 | melee targets are poisoned (the sacrificial blade's poison), Hunter's (15% less damage from animals) | +14 lb frame weight (7 pieces x 2) | Armorer 1 + Blacksmith 1 (1) | 22 steel, 10 screws, 16 copper, 2 rubber (50) | yes | look |
| 2 | Actuated | lean back pack, shoulder pads, leg panels | light and mobile | defense and speed | 120 | 120 | 75 | Sprinter's, Fortifying | ? | Armorer 2 + Robotics Expert 2 (19) | 24 steel, 12 ceramic, 12 adhesive, 18 rubber (66) | yes | built |
| 2 | Invader | same look as Armored | stealth | evasion | 100 | 100 | 75 | Chameleon (20%, sneaking and still), Cunning, Cloaking (Far Harbor legendary: invisibility when hit in melee) | ? | Armorer 2 + Science 2 (17) | 24 steel, 12 ceramic, 12 adhesive, 18 rubber (66) | yes | model |
| 2 | Merciless | ribbed shoulders, boxy tank back | rough bruiser | offense | 100 | 100 | 60 | melee targets bleed, melee targets irradiated, Fortifying, Titan's (15% less damage standing still) | +21 lb frame weight (7 pieces x 3) | Armorer 3 + Blacksmith 2 (25) | 26 steel, 13 screws, 14 copper, 18 adhesive (71) | yes (sticks out) | look |
| 2 | Devil | scrap-raider patchwork, Primal's flat back | scrap DoT | offense | 63 | 63 | 60 | melee targets bleed and are poisoned, Assassin's (15% less damage from humans), Cunning (+1 Agility and Perception) | +21 lb frame weight (7 pieces x 3) | Armorer 2 + Blacksmith 2 (16) | 20 steel, 9 screws, 17 copper, 4 rubber (50) | yes (asymmetric) | look |
| 3 | Fury | your mash-up: Gorgon legs, Merciless arms plus the Raider cap, close spiked front, fan back pulled in | fast bruiser | offense | 150 | 150 | 75 | melee targets bleed, melee targets irradiated, melee targets poisoned, Powered (faster action points), Sprinter's, ? | +35 lb frame weight (7 pieces x 5) | Armorer 3 + Blacksmith 3 (29) | 12 steel, 12 screws, 14 copper, 20 adhesive, 2 rubber, 15 aluminum (75) | yes (the favourite) | look |
| 3 | Warmonger | spikes, wide back drum, long wrapped legs | heavy bruiser | offense and defense | 170 | 170 | 90 | melee targets bleed, melee targets irradiated, Punishing, Duelist's, attackers may be set on fire (Far Harbor legendary, `dlc03_ench_mod_Legendary_Armor_ChanceToBurnMeleeAttacker`) | +35 lb frame weight (7 pieces x 5) | Armorer 4 + Blacksmith 3 (39) | 2 steel, 13 screws, 14 copper, 30 aluminum, 24 adhesive (83) | yes (back is large) | look |
| 3 | Hydraulic | pistons, hoses, motor discs | brute and mobility | offense and mobility | 200 | 200 | 75 | Strength +2, Endurance +2, higher jumps, no falling damage (all built) | none | Armorer 4 + Robotics Expert 2 (39) | 56 steel, 56 rubber, 56 ceramic, 28 adhesive (196; trim?) | yes | built |
| 3 | Voltaic | coils, discs, big back unit, electric glow | energy and tech | offense (energy) | 155 | 195 | 90 | attacks, melee and ranged, also deal energy damage: +10% of each hit (own version, see notes), the Overboss EMP field (energy damage to people nearby; `DLC04PA_mod_Lining_FieldGen_EMP_CloakEnch`, Nuka-World; written for power armor, so it needs a test on a player), Powered, Sharp, VATS Enhanced | none | Armorer 3 + Science 3 (28) | 24 steel, 24 rubber, 24 ceramic, 12 adhesive (84) | yes | look and glow |
| 3 | Infiltrator | same look as Armored | top-tier stealth | evasion | 145 | 145 | 75 | the Chinese suit's stealth (Chameleon 50% sneaking, moving or still; needs AP above 1; drains 2 AP only while sneaking and moving), Powered, Sprinter's, Cunning | none | Armorer 4 + Science 3 (39) | ? | yes | new |

Gates are proposals, to iterate. A perk rank can be bought at its level at the earliest. Grim (formerly Raider; the in-plugin name is still Raider) is cheap and open from level 1.

## Reference: what the robot workbench gives for the same pieces

Not used by the build; for comparison. Sums over the pieces each frame uses (rough kits: the sum of the pieces' tier numbers plus 5 for the waist plate every rough frame now has). Robot numbers are on the robot's scale, yours on the player's.

| Option | Workbench DR / ER | Workbench effects |
|---|---|---|
| Armored (factory plates) | 24 / 12 (4 / 2 each) | none |
| Actuated | 96 / 96 (16 each) | more melee damage, more carry weight, a little faster legs |
| Voltaic | 120 / 120 (20 each) | melee also deals energy damage, more melee damage, more carry weight |
| Hydraulic | 150 / 150, 175 with the waist ring (25 each) | chance to stagger melee targets, more melee damage, more carry weight |
| Fury | 79 | bleed (front, rear, legs), irradiated (arms) |
| Warmonger | 89 | bleed (front, arms, legs), irradiated (rear) |
| Merciless | 83 | bleed (front, legs), irradiated (rear, arms) |
| Gorgon | 85 | bleed (front, rear, left arm, legs), irradiated (right arm) |
| Devil | 48 | bleed (front, rear), poisoned (right arm) |
| Grim (was Raider) | 54 | poisoned (rear) |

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

Sums for the frames we use (the Workbench columns above): Actuated 6 x 16 = 96; Voltaic 6 x 20 = 120; Hydraulic 6 x 25 = 150, or 175 with its waist ring; factory plates 6 x 4 = 24 DR and 6 x 2 = 12 ER. A rough kit is the sum of its six pieces' tier numbers plus 5 for the waist: Warmonger 6 x 14 + 5 = 89, Merciless 6 x 13 + 5 = 83, Primal 6 x 5 + 5 = 35 (Primal's own waist is its seventh piece).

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
- **Poison resistance (your rule, 2026-12-04):** every option from tier 1 up has it. Vanilla's Poisoner's gives +25; say if you want a bigger number (we can write our own at any size). Unarmored has none.
- **Radiation (RR):** the frame is meant to be immune-ish, so the table now shows RR as a real number (Unarmored 10 / 10 / 60; most options 60, tier 2 light frames 75).
- **Carry weight (your rule, 2026-12-04):** a frame may cost carry weight, but robots start with higher Strength, so a player is hurt less than the robot is. Do not charge the full penalty: add weight to the pieces at about **5 pounds a piece for every 20 of carry weight the vanilla piece takes** (a 20 piece gets +5 pounds; two pieces at 20 get 5 each). Fill the "Carry weight" column with the per-piece weight and what it buys.
- **Bleed / poison like the sacrificial blade:** copied from our PAX work (hidden perk on the worn item, applied on a melee hit; bleed 2 for 5 seconds from `EnchWeapModBleed`, poison 3 for 10 seconds from the legendary poison effect). PAX worked in game; you confirmed it works on melee hits too, so no extra test is needed for the idea.
- **Craft level:** read from DLCRobot.esm's recipes for the same pieces: Standard plates and Actuated need no perk; Voltaic Armorer 2; Hydraulic Armorer 3; Wasteland 01 to 03 none, 04 to 05 Armorer 1, 06 Armorer 2, 07 to 09 Armorer 3, 10 Armorer 4. Every Armorer rank needs Strength 3. The character level each rank needs is not in the data I read. No armor recipe asks for Science or Robotics Expert (only heads, limbs and the shock claws do). Our options can ask for any perk, as the table suggests for Invader and Infiltrator.
- **Open:** Hydraulic's poison resistance (no row yet), Voltaic, Infiltrator and the three tier-3 rough frames (Fury, Warmonger, Gorgon): the next round.
- **Balance (your calls, 2026-12-04):** DR varies within a tier on purpose: strong effects (bleed) earn more armor, so Devil is 63 / 63 / 60. Actuated stays 120. The melee effects (bleed, poison, irradiate) are kept for every build, since PAX found that some melee effects also boost ranged hits.
- **Primal dropped from the lineup (your call, 2026-12-04):** no Armor option. Its parts stay in use: its waist plate is on every rough frame, and the Devil kit uses its flat back and left arm. The plugin still has the built Primal frame until the next build removes it.
- **Where this set sits (your note, 2026-12-04):** these are an early to mid-game set. Late game a player wears Ballistic Weave under five legendary pieces, so nothing here has to be very strong. Actuated is the generic mid-game good set; the spiked frames' bleed and poison are the strong ones and are balanced with armor, not nerfed.
- **Tier 3 first proposals (2026-12-04, for you to change):** Hydraulic stays 200 (built). Voltaic leans energy (ER above DR). Infiltrator is the ghost with less armor than the brutes. Fury and Warmonger split the rough top: Fury is the fast spiked bruiser, Warmonger the heavy one. Gorgon (tier 2, maybe) is a spiked fan back with Punishing. Carry weight: no carry-weight penalty, only frame weight per piece (seven pieces): tier 1 rough +2 lb a piece (+14), tier 2 rough +3 (+21), tier 3 rough +5 (+35). Hydraulic, Voltaic and Infiltrator take none.
- **Energy damage, how the robot does it (read from DLCRobot.esm):** every Voltaic piece carries an enchantment that adds +2 to a hidden robot value (`DLC01Bot_EnergyDamage_AV`); a robot perk (`DLC01Bot_EnergyDamagePerk`, with an energy-damage condition) turns that value into extra energy damage on its melee hits, scaled at 0.01 per point, so six pieces (+12) is about +12% of the hit as energy damage (reading: the exact scaling is inferred). A player has neither the value nor the perk, so ours is our own hidden perk or melee on-hit effect (the PAX bleed and poison method), sized to taste.
- **Voltaic energy damage set at +10% (your call, 2026-12-04)**, where the robot's six pieces give about 12%. Applies to melee **and ranged** attacks (your correction: on the robot it boosts both; the game's text says "melee" and I had only read that, so the exact entry point is unconfirmed). Written as our own on-hit effect with no weapon-type condition, so it covers every attack.
- **Calibration (your numbers, 2026-12-04):** one set of Ballistic Weave (110) plus five heavy shadowed combat pieces is 221, with heavy polymer 246 (about 50 lb), light shadowed 169 (about 20 lb). The linings on those pieces are utility, not armor, so the frame's table numbers compare directly. Tier 3 aims near that: Hydraulic 200 (about 81 to 90%, plus the jump), Warmonger 170, Voltaic 155 / 195, Fury 150, Infiltrator 145. Damage-dealing frames can sit lower because their offense is strong.
- **Situational legendaries at tier 2 (your call, 2026-12-04):** a few T2 options carry one effect that is not useful everywhere: Devil has Assassin's, Gorgon has the chance to freeze melee attackers.
- **Tier 2 tuning (assistant's pick, you had no strong opinion, 2026-12-04):** Merciless 88, Gorgon 80, Invader 100 (the 39-lb frames get real armor for their weight; Gorgon stays under Merciless), and Actuated's gate moves to level 25 so the best-armored tier 2 frame is not also the earliest and cheapest.
- **Progression pass (2026-12-04):** gates staggered so tier 2 arrives from about level 16 to 25 (Devil 16, Invader 17, Actuated 19, Gorgon and Merciless 25) and tier 3 from 28 (Voltaic 28, Fury 29, then Hydraulic, Infiltrator and Warmonger at 39). Armored opens at level 1 with Grim so both chains start at once. Costs swapped so they rise with tier: Armored 42 and Actuated 66; Gorgon 69 and Fury 75. Thin options got a situational effect: Armored has Troubleshooter's, Grim has Hunter's.
- **Soft floor at level 15 (your note, 2026-12-04):** the Automatron DLC does not start until about level 15, so gates under 15 (Grim and Armored at level 1, Devil-era 13) all mean "as soon as you have the DLC". The real spread starts at tier 2 (16 to 25).
- **Gorgon dropped (your call, 2026-12-04):** it looked too much like Fury. Its legs stay in Fury; the plugin keeps its slot reserved.
- **Merciless raised to 100 (2026-12-04)** after dropping Gorgon: it matches Invader, and the step up to Fury is 50.
- **Ranged-friendly additions (2026-12-04):** the on-hit riders stay melee-only; instead Devil gets Cunning, Merciless gets Titan's, and Fury swaps Fortifying for Powered.

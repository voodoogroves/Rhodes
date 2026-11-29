# PAX lore, recipe discovery and the training hat

How recipes and lore are found, and the Advanced Training hat. Updated 2026-11-29 (evening).

State, next steps and open questions are in [`../handoff.md`](../handoff.md). Design only so far: no records, scripts or game models are built for this area.

## Holotapes and recipes (owner, 2026-11-29)

- One PAX holotape that gathers sections. An engineer has been leaving tapes around.
- Picking up **any** tape gives the Introduction plus that tape's section. Order does not matter.
- Recipes are **hidden** until unlocked.
- Unlock trigger: whichever is easier to code and runs without errors. So: **on pickup** (one script event).

| Section | Contents |
|---|---|
| Introduction | PAX, and what the engineer leaving the tapes is doing |
| Advanced Training | The training options (SPECIAL cost) |
| Scrappy Raider Armor | Teaches the Raider plans |
| Super T45 | A separate tape; armor not designed |

First release (owner, 2026-11-29): the training options include a recipe to craft the training helmet if it is lost, and an already crafted helmet is found in the world.

### How it would work (assistant proposal)

- What lies in the world only looks like a holotape. Its script runs on pickup (`OnContainerChanged`, new container is the player): sets the section's unlock flag, gives the PAX holotape if the player has none, shows a message, removes itself.
- The PAX holotape is a terminal holotape: one menu, each section shown when its flag is set.
- Recipes test the same flag.
- No quest needed. One with no objectives could hold the state if a "find the engineer" thread comes later.
- Parked: recipes appearing only when a menu entry ("Load schematics") is selected.

### Known and untested

- Read: vanilla `RR201HolotapeTrackingScript` extends `ObjectReference` and uses `OnContainerChanged` on a holotape.
- Tested in game: a failed `HasPerk` condition greys a recipe, so a perk cannot hide it. A failed `GetItemCount` condition hides one.
- Untested: whether a failed `GetGlobalValue` or `GetStageDone` condition hides our recipe; terminal menu entries with conditions; a tape removing itself during pickup; pickup from a container as well as from the world.

### First discovery test (not built)

A separate small plugin: three recipes gated three ways (global, quest stage, item count), then one pickup tape that unlocks one.

## Advanced Training (owner, 2026-11-29)

- Done **outside power armor**, wearing the hat.
- Tone: "we're going to sacrifice a SPECIAL stat and your Pip-Boy is going to train you on something real fast."
- Start: a menu entry on the PAX holotape checks that the hat is equipped, then lets the player select the training. It also checks for no power armor. Needs a menu script, unlike the pickup unlock. Untested.
- Cost (already in [`../common.md`](../common.md)): lower a named base SPECIAL stat by 1 per rank, which the player can rebuy with a perk point. Method in [`../perks/notes.md`](../perks/notes.md), "Perk cost mechanism".
- Assistant suggestion, not answered: ask to confirm before taking the cost.

## The training hat

**Design F2** (owner picked F, then agreed the changes; the redraw is not yet judged):

- The Protectron head's shell shrunk to a full hood over the wearer's head, base game only.
- See-through glass, so the face shows.
- The Protectron's insides on top, toward the back of the dome.
- A coil on each side, two vacuum tubes, loose wires.
- One light on a short stalk; steady first, blinking was the owner's early idea.
- The owner allows shaving the hood's sides for the shoulders.

Assistant reservation: the light stalk may look thin and tall; if so, shorten it and enlarge the bulb.

Pictures in `~/Downloads/PAX-training-hat/`: `hat_f2_chosen.png` (current), `hat_compare.png` and `hat_a`–`hat_f` (earlier options: A–C mining helmet, D plain hood, E open hood, F the pick). Part colors only separate parts.

### Mockup script

`fo4-pax` `models/mockup_hat.py`; function `chosen` is F2. Its header lists the meshes to extract with `baunpack` (all from `Fallout4 - Meshes.ba2`) into a scratch folder.

```
python3 -I models/mockup_hat.py --pick MESHES ~/Downloads/PAX-training-hat
```

`--pick` draws F2 only (about a minute or two); without it, all options.

### Facts for the model build (read or measured offline)

| Item | Detail |
|---|---|
| Shell and glass | Shape `ProtectronHead` in `actors/protectron/protectron.nif`, upright. Loose parts, largest first: shell, glass, neck block (left out), trim |
| Insides | `actors/robot/parts/headprotectron.nif`, in bone space (X up, Y forward). Stand up with (x, y, z) → (−z, y, x). Drop `LightPlane` and groups of 4 triangles or fewer (flat effect cards) |
| Spinning parts | Weighted to `SpinBone01`/`002`/`003`; whether they can spin on a hat is untested |
| Size and place | Shell scale 0.56, middle at (0, 2.5, 2) on `basemalehead.nif`; no face vertex pokes through |
| Shoulders | `malebody.nif` shares the head's coordinates. Neutral pose needs no real cut |
| Other parts | `props/ms11powerrelaycoil.nif`, `props/vacuumtube01.nif` |

**Not checked:** head turns and animation, female body, hair, glass transparency in game (faked in the preview), the light, how the hat blocks other head gear.

## Recipe section at the bench

The owner asked for PAX recipes to sit in a `PAX` section instead of Utility. Written, built offline, then backed out so as not to disturb the Raider session. Not tested in game.

- `~/Downloads/PAX-category.patch` targets the archived test builder. Make the change in `fo4-pax` `build/build_plugin.py` instead (it still uses `RECIPE_UTILITY`).
- Change: add a `KYWD` record with `EDID` `PAXRecipeCategory`, `CNAM` `0x00FFFFFF`, `TNAM` 9, `FULL` "PAX" (layout of vanilla `RecipeUtility` `0006980C`), and use it as each recipe's `FNAM`. The test used ID `0x010008F0`; check it is free, and that the header's next object ID is above every used ID.

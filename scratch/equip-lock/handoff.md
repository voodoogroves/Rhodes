# Handoff: equip-lock
Updated: 2026-12-04 (evening), from VS Code on Steam Deck. Notes only, nothing built or tested.

## Design sketch (owner, 2026-12-04)

The cryopod is the equipment. The player enters it to **enable or disable** the function. Flow: enter animation, fade to black, exit animation. The exit is the trigger: the "surgery" has been done, so the locked item stays on (or comes off, on the second visit). Nothing else toggles the lock.

Open points: which item(s) get locked (a fixed outfit or whatever is worn); how the pod knows the current state (a global or the lock flag itself); whether to add a message or holotape for feedback; fade method (the vanilla `vaultExitCommonWealthSCRIPT.psc` fades with an imagespace and a timed wait, a pattern to reuse); hook the toggle to the furniture's exit event (`OnExitFurniture`, or `OnSit` for the start).

## Fiction (owner, 2026-12-04)

Pre-war precedent: Nuka-World shows a head kept alive in a jar, and robobrains are extracted from people. Re-attaching is not shown, but cryopods now are: **the pod holds your frozen body**.

- Go into the pod; exit with a **robot body and your own head** (an FO4-Assault frame). Looking into the pod afterward shows your **headless body**.
- In robot form you can **swap frames at another workbench**.
- To go back, enter the pod again and exit with your **full human body**.

Consequences for the design:
- The lock means "stay in robot form": you cannot go human by any means except the pod. It is not a lock on one specific frame.
- Frame swaps at the workbench must stay allowed, so the workbench has to swap through script (unlock, change, relock) or the lock must cover "the body slot is a frame", not one item.
- The pod needs an **occupied state** (a headless body visible inside while you are a robot). Candidates: a prop or actor in the pod, or one of the pod's own sequences (Occupied, Frozen).
- Where it is taught: a hidden lab, reached by a new door off Vault 111 or another cryo area. A terminal and holotape logs teach the surgery; the buildable pod recipe unlocks from it. Open: one-time unlock or per-frame recipes (undecided).

## Idea

Interact with a piece of equipment (a workshop object or furniture) and an armor piece or outfit is **locked on** the player. The player cannot take it off, and no stray menu or other place can undo it. Interacting with the same equipment again **removes** the lock. Possible pose or "treatment" on the furniture (sitting or lying).

## Research so far (2026-12-04, web searches plus local reads; nothing tested)

- **The lock:** `Actor.EquipItem(akItem, abPreventRemoval=true, abSilent)`. The CK wiki says the flag stops the player removing the item. Vanilla uses it: `VertibirdTurretScript.psc` (`EquipItem(turretWeapon, true, true)`), unlocks with `UnequipItem(turretWeapon, false, true)` then `RemoveItem`, and stores the prior weapon first and re-equips it.
- **Pose and control hold:** Vault-Tec Workshop (Vault 88) surgery and barber chairs (`DLC06:WorkshopSurgeryChairScript`, `WorkshopBarberChairScript`, in `DLCworkshop03 - Main.ba2`): `OnSit` takes an `InputEnableLayer` and disables player controls; released on exit. Only strings read so far (compiled).
- **Prior art for locked worn items:** Latex Collar Curse (Lovers Lab FO4, MCM unequip), The Train's shock collar (removal script). Neither read yet.
- **Not prior art:** the CR75L wedding ring (quest alias, probably Misc item; unread). The Vault 88 jumpsuit is a worn check, not a lock.
- **Pitfall:** `UnequipItemSlot` can leave items locked and hidden; use `GetWornItem` then `UnequipItem`. Removing a mod can leave armor stuck (`unequipall`).

## To test (the open question)

Does `abPreventRemoval` also stop a **conflicting item being equipped**? Equipping a second item that shares a slot normally unequips the first. Unknown whether the engine refuses the swap, refuses the second item, or removes the locked one anyway. Test, in order:

1. Lock a body-slot outfit, then try to wear another outfit or armor sharing that slot, from the Pip-Boy.
2. Same with a piece sharing only some slots (a hat over a hair or head slot, a coat over the body).
3. Power armor entry while locked.
4. Save, reload, and check the lock still holds (the flag may not survive).
5. Unlock only from the equipment: confirm nothing else can (workshop scrap, console aside).
6. Weapons: draw or switch while a weapon is locked (the Vertibird case).

If the swap is not blocked, fall back to an `InputEnableLayer` with `abMenu` while locked, or a guarded `OnItemEquipped` handler.

## Console shortcut (untested, 2026-12-04)

The old Bethesda console `equipitem <formID> <flag>` takes a prevent-removal flag. Try `player.equipitem <formID> 1` on a vanilla outfit, then test items 1 and 2 above from the Pip-Boy with no script. Undo with `player.unequipitem <formID>` or `unequipall`. The console cannot test activators, saves or `InputEnableLayer`, so the final mod still needs a script.

## Pose candidates (2026-12-04; filenames only, poses not yet seen)

Chosen shortlist: **cryopod** (upright is fine if external arms can act) and **hospitalbed**. Others in vanilla `Fallout4 - Animations.ba2`: `memorylounger`, `memorylounge`, `memorydenchaiselounge` (own enter, exit, idle; first-person set), `sleepbed`, `floorbed`, `barber/patron`, `woundedsitting`.

- `cryopod` has a **furniture behavior graph** (`meshes/furniture/cryopod/behaviors/behavior.hkx`, `characters/character.hkx`, `cryopod01.hkx`), so the pod itself animates (lid and so on). It also has player-side sets: `cryopodexit` (enter, exit, bang on glass, idle), `cryopod/cryopodawake`, `cryopodawakepanic` (idles and flavors).
- `hospitalbed` has `PoseA` and `PoseB` idles with left or right enter and exit. The bed meshes are static (no behavior graph); a workshop-placeable `workshophospitalbed01.nif` exists.
- External arms: reuse of the pod's own graph is the cheap route. New arms would need a new behavior graph (Havok tooling), or a separate animated actor or prop.

### Cryopod graph read (2026-12-04, strings only; unpacked in the session scratchpad)

- The graph (`behavior.hkx`, Havok 2014.1) is a **state machine** whose states play **animation sequences stored inside the pod's own `.nif`** (13 `BGSGamebryoSequenceGenerator` nodes). The skeleton is the generic `SingleBoneSkeleton`, so the graph moves nothing itself; the nif's animated nodes do the work.
- States: GameStart, Ready, Enter (EnterCryo, EnterIdle), Occupied (OccupiedCryo, OccupiedIdle), Freeze (Freezing, Frozen, Frozen to Thaw), Exit (ExitCryo, ExitIdle). Event `DRSVault111CryopodOpenLP` and `sitStartFromStand` seen.
- `cryopod01.nif` has the sequences (Enter, Exit, Freezing, Frozen, Thaw, Occupied, Ready, GameStart) and animated nodes named **`arm`, `arm0`, `arm2`, `arm3`, `door`**. So the pod already has moving arms and a door/lid. What the arms do on screen is unknown (strings only; not seen in game).
- Variants: `cryopod00` and `cryopod02` also have arms (`arm004`..`arm007`) but no named sequences.
- Implication: reusing the pod gets the door and arms for free via its own states; **new arm motions would mean editing the nif's sequences and the graph**, not a new skeleton.

## Next

Small prototype: one activator toggles a global and the lock. Then optionally furniture for the pose, based on the Vault 88 chair. Optional first: read Latex Collar Curse scripts, and decompile the Vault 88 chair scripts.

## Design clarified (owner, 2026-12-04, evening; supersedes the sketch where they differ)

- **What is locked:** the **robot body path**, not any frame and not a slot. The one modular Assault Frame is the locked item; Armor mods, linings and paint change freely at the workbench and never touch the lock. (Untested: whether the workbench lets you mod an item that is worn and locked.)
- **Leaving:** deliberate, gated, maybe easy, but only through the pod. Entering the pod again unlocks the frame, takes it off and returns the human body. Proposed: keep the frame item and its mods in the inventory (they cost materials).
- **One pod, one toggle:** the pod reads the lock flag to know whether you enter as human or as robot. It is a toggle: same furniture, same exit trigger, either direction.
- **Occupied state:** the pod you used shows your headless body. Any pod works for the return trip, so a scrapped pod never strands you; only a pod you used shows the body. (Owner: "correct, that works".)
- **Teaching and gating:** a lab where the surgery can be done first. A small quest there teaches it; finishing it sets a global that unlocks the **buildable pod** recipe once (per-frame recipes: no). Then you build pods in your settlements. Hiding a recipe behind a global: Alexandria `fo4-recipes-and-gates`.
- **Upgrades:** already gated by perks (the Gate column in `fo4-assault-frame` `docs/tiers.md`); the pod adds no second gate.
- **Power level:** frames are meant to be **weaker than traditional armor but more fun** (effects and fiction, not DR). Their numbers stay: a tricked-out end-game player has 200 to 250+ base armor plus six mixed legendary effects (more under UCO), so frames at 150 to 200 do not approach that. No change to the `fo4-assault-frame` `docs/tiers.md` numbers.

Optional: store the human outfit at entry and re-equip it on return (the Vertibird pattern stores and restores the prior weapon).

## Open

- Which item or items the pod locks on entry (the frame must already be in the inventory, or the pod gives it).
- Feedback message or holotape; fade method (`vaultExitCommonWealthSCRIPT.psc`).
- Lab location (a new door off Vault 111 or another cryo area) and the small quest's shape.
- Everything under "To test" above still stands, plus: can the workbench mod a worn, locked frame?

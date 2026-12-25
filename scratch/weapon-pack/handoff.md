# Handoff: Fallout 4 weapon pack
Updated: 2026-12-24, from claude.ai on the phone

## State

A separate Fallout 4 mod, **related to PAX but not part of it** (owner, 2026-12-24). No repo yet, nothing built. The two are loosely coupled: each works without the other, and a PAX suit can make something in the pack better without either one naming the other.

| Item | State |
|---|---|
| **Fetcher** (working name): a grenade that comes back and pulls loose items to you | Idea, below |
| **Teleport grenade**: throw it and you go where it lands | Idea (owner, 2026-12-24), below |
| **Arm blades as fist weapons** | Idea, notes in PAX, below |
| **A mace and/or an axe** | Idea (owner, 2026-12-24) |
| **A very large wrench** | Idea (owner, 2026-12-24), below |
| **Power armor mods**, at some point | Idea (owner, 2026-12-24), below |

### The Fetcher

**Owner:**
- Throw it and you get another.
- It pulls **loose items** near where it lands toward you. Not enemies.
- It needs the perk that shows the throwing arc, so the arc is the aim.
- Low range and speed to start. PAX's Sapper throws farther (its Handy torso speeds up anything thrown), so the grenade gets better in that suit.

**How it might work (assistant, nothing tested):**
1. The grenade does no damage. Where it lands, its explosion leaves an invisible marker.
2. A script on the marker finds loose items nearby and moves them to the player. Plain Papyrus, no script extender.
3. The same script gives the grenade back, so only one is in the air at a time.
4. The recipe asks for Demolition Expert 2, the vanilla perk that shows the arc.

**Why a grenade:** plain scripts cannot read what is in the crosshairs, and the interact distance is a game-wide setting that needs the script extender to change in play. A grenade knows where it landed.

**To check:**
- [ ] Can an explosion leave a scripted marker, and does the script run?
- [ ] A grenade that never goes off is not given back: keep the recipe cheap, or give it back another way
- [ ] Does a harmless blast anger settlers?
- [ ] Skip owned items, so it never steals
- [ ] Many items at once: does pulling them stutter? Containers and bodies stay out; another looting mod's author says they often froze the game
- [ ] It takes the grenade slot, so frags have to be swapped out

### The teleport grenade

**Owner:** throw it, and you go to the spot. **It does not replenish:** each one is used up, so the crafting cost is the price: a complex recipe, and **every grenade takes one synth component**.

**Proven by others, so the idea works in Fallout 4:**
- *Blink Grenades* (Nexus 19065) moves the player to where the grenade lands. It fixed a permanent falling animation along the way. Its "Infinity" version returns to the inventory after each throw and costs action points, which is the Fetcher's comeback too.
- *Teleport Grenades and Missiles* (Nexus 50573) says it goes through solid objects.
- Learn from how they behave; write our own records and scripts.

**Same base as the Fetcher (assistant, untested):** grenade, projectile, explosion, an object left at the landing spot, and a script on it. One moves items to the player, the other moves the player there. Build that base once.

**To check:**
- [ ] In power armor: does the move work, and does the suit land cleanly?
- [ ] No stuck falling animation, no fall damage
- [ ] Landing inside a wall, under the map, or behind a locked door that a quest needs shut
- [ ] Companions: left behind, or do they catch up?
- [ ] How many synth components can a player really get? If few, one craft could make two or three grenades (proposed)
- [ ] Sapper's longer throws make this one much stronger too: is that still fine?

### Arm blades as fist weapons

Blades that count as unarmed weapons, so the suit keeps the unarmed block. The method and the one thing to check first (which animation type blocks like unarmed) are in `fo4-pax` `docs/attachments/notes.md`, last section. That stays the source until this pack has a repo.

### The very large wrench

Sapper's tool bonus in PAX goes by a list of exact weapons, so a brand new weapon would not be on it. One way to keep the two mods apart (assistant, untested): make the wrench a workbench mod for a vanilla weapon that is already on the list. It would then count as a tool with nothing linking the mods.

**Owner (2026-12-24): the Sledgehammer or the Pipe Wrench, either works.** The Sledgehammer is two-handed, which suits something very large. The Pipe Wrench is one-handed: the natural upgrade, but swung in one hand. Proposed: Sledgehammer first.

### Power armor mods

**Owner:** some PAX-style effects as mods you can slot where you want. **The assistant's reading, confirm:** ordinary workbench mods for any power armor, for players who want an effect without wearing the PAX suit. Open: which effects, and whether the suits' special ones (torso and helmet) stay out so the suits keep their identity.

## Next

Test Sapper's longer throws in PAX first. Then a throwaway plugin with only the Fetcher: land, pull one item, come back.

## Open questions

- The pack's name, and the Fetcher's. With power armor mods in it, "weapon pack" may no longer fit.
- Which effects become power armor mods?
- A mace, an axe, or both?
- Do items land at your feet or go straight into your inventory? "Towards you" reads as at your feet.
- Which loose items count: everything, or only ammo and junk?
- Teleport grenade: what else goes in the recipe besides the synth component?
- When does it get its own repo?

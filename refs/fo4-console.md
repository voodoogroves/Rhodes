# Fallout 4 console commands

Generic commands we reuse, one per code block so each copies with a click. Open the console with `~`. Mod-specific commands (batch files, test spots, item IDs) live in that mod's repo.

Status: spawn IDs for the ghoul and Protectron were used in game; the Mirelurk Hunter and Super Mutant IDs come from the game files and are not yet confirmed in game.

## Spawning

Five feral ghouls (leveled, no legendaries):

```
player.placeatme 0022B62D 5
```

Protectron (`LvlProtectron`, plain, no quest attached):

```
player.placeatme 00106B07
```

Mirelurk Hunter (armored target, armor 85):

```
player.placeatme 00064C5E
```

Super Mutant, melee (unarmored control, armor 10):

```
player.placeatme 00088F14
```

## Test toggles

God mode (run again to turn it off):

```
tgm
```

Stop enemies fighting you (run again to restore):

```
tcai
```

Freeze all AI, so enemies stand still (run again to restore):

```
tai
```

Stop enemies noticing you:

```
tdetect
```

Free camera:

```
tfc
```

No-clip, for when you land inside a wall (run again to turn it off):

```
tcl
```

## Finding and adding items

Find an ID by name; the last word is the record type (ARMO, WEAP, BOOK, MISC, PERK):

```
help "name" 4 WEAP
```

Add an item to your inventory:

```
player.additem <ID> 1
```

.44 ammo:

```
player.additem 0009221C 30
```

## Checking results

Click the enemy with the console open first, so its ID shows at the top. Then read its armor:

```
getav damageresist
```

Energy resistance:

```
getav energyresist
```

Current health (note it, land one hit, run it again; the difference is the damage):

```
getav health
```

Whether you have a perk (1 = yes):

```
player.hasperk <ID>
```

Read one of your own stats:

```
player.getav <stat>
```

Your position (run once each for x, y and z):

```
player.getpos x
```

## Moving and resetting

Go to a cell by name (the first-time command for any location):

```
coc <CellName>
```

Heal fully:

```
player.resethealth
```

Set the hour (for lighting or daytime tests):

```
set gamehour to 12
```

Pass 200 days (resets respawning areas):

```
set gamedayspassed to 200
```

## Notes

- `getav` on an enemy was not reliable for health in one session; if it disagrees with what you see, trust what the console prints and report the number.
- A spawned enemy's stats can differ from the base record (inherited values, leveled actors).
- The Cheat Terminal mod can also spawn items and apply legendary effects without the console.

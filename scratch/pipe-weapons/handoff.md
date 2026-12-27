Phase: Concept

# Handoff: pipe weapons (Fallout 4)
Updated: 2026-12-27, from VS Code on the Deck

## State

A Fallout 4 mod just for pipe weapons, with its own repo and its own plugin (owner, 2026-12-27). Split out of the [weapon pack](../weapon-pack/handoff.md), and not part of PAX. No repo yet, nothing built.

The design is in [`pipe-guns.md`](pipe-guns.md):

| Item | In short |
|---|---|
| **Heavy stock and drum pipe rifle** | Workbench parts that turn the pipe rifle into a heavy gun; 150 rounds proposed |
| **The 4 x 6** | Four pipe revolvers turning like a Gatling laser, 24 shots |
| **The organ gun** | Six barrels, one volley, and it plays a tune |

## Read from the game files (2026-12-27)

From `Fallout4.esm`. Nothing here is tested in game.

- **Confirmed:** pipe rifle 13 damage and 12 rounds, its drum 48; pipe revolver 24 and 6; pipe bolt-action 34; Minigun 8 and 500.
- **No automatic receiver for the pipe revolver** turned up.
- **Test 5, partly answered:** the Gatling laser's barrels are workbench mods with their own models (`GatlingLaserBarrelStandard.nif`, `GatlingLaserBarrelSuper.nif`), so they can be swapped. Whether the spinning part is in them is not checked.
- **The .308 pipe revolver already does 42** (+75%), more than the 36 proposed for the 4 x 6's heavy caliber.

| Record | Id |
|---|---|
| `GatlingLaser` | `000E27BC` |
| `mod_GatlingLaser_BarrelMinigunLaser_Standard` | `00136453` |
| `PipeGun` | `00024F55` |
| `mod_PipeGun_Mag_ExtraLarge` (the 48-round drum) | `000BB016` |
| `PipeRevolver` | `0014831B` |
| `mod_PipeRevolver_Receiver_MoreDamage3_AmmoConversion` (.308) | `00148359` |
| `PipeBoltAction` | `0014831A` |
| `Minigun` | `0001F669` |

## The 4 x 6 is too weak as proposed

Worked out, no perks, reloads left out. Armor formula used: damage x 0.5 x (damage / DR)^0.366.

| | Damage x rounds/sec | No armor | Against 100 DR |
|---|---|---|---|
| Automatic pipe rifle | 10 x 12.7 | 127/s | 27/s |
| 4 x 6, normal | 24 x 3 | 72/s | 21/s |
| 4 x 6, overclocked | 18 x 5 | 90/s | 24/s |
| 4 x 6, .308 | 36 x 2 | 72/s | 25/s |
| 4 x 6 at 40 damage *(proposed)* | 40 x 4 | 160/s | 57/s |

A normal automatic pipe rifle beats every version. So either the damage goes well above the revolver's own, or it fires faster.

## Next

The test list in [`pipe-guns.md`](pipe-guns.md), "Test first". Proposed first: a copy of the Gatling laser at 4 rounds a second and 40 damage, with no new model. It shows whether the 4 x 6 is fun and whether the slow spin looks right.

## Open questions

- The 4 x 6's damage: stay with the revolver's own, or go to about 40?
- The mod's name, and the repo's
- When does it get its repo?
- The rest are at the end of [`pipe-guns.md`](pipe-guns.md)

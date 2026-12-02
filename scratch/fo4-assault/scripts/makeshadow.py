#!/usr/bin/env python3
"""Make the combat armor plates' black ("shadowed") palette and materials. Standard library.

  python3 -I makeshadow.py EXTRACTED OUTDIR

EXTRACTED holds materials/armor/combat/combatarmor_{arm,leg,torso}.bgsm and
textures/armor/combatarmor/combatarmor_palette_d.dds from the game. The combat armor's diffuse is a
grey mask and its colour comes from the palette the material names (as the T-45's did), so a new
palette recolours all of it. Writes OUTDIR/Textures/Assault/CombatShadow_palette.dds (every entry
pulled to a dark graphite, except the columns the hard plates use, which become the frame's yellow) and OUTDIR/Materials/Assault/CombatShadow_{Arm,Leg,Torso}.bgsm (the vanilla materials
naming it). Output is derived from game files: keep it out of every repo.
"""
import math
import os
import struct
import sys

OLD = b"Armor/CombatArmor/CombatArmor_palette_d.dds"
# (vanilla material, ours, palette): the shadow palette (plates yellow, the rest graphite) and the metal one (plates, straps and
# buckles yellow; only the near-black pouches and rubber stay graphite). The chest's vest fabric uses the first, its straps and belt the second.
PALETTES = {"CombatShadow": 132.0, "CombatMetal": 256.0, "CombatPouch": None}     # name -> top of the yellow grey band (None: the pouch palette)
POUCH_FABRIC, POUCH_SPAN = 45.0, 30.0       # below this grey the pouch stays graphite; over the next span the game's own colour comes in
MATERIALS = (("combatarmor_arm", "CombatShadow_Arm", "CombatShadow"), ("combatarmor_leg", "CombatShadow_Leg", "CombatShadow"),
             ("combatarmor_torso", "CombatShadow_Torso", "CombatShadow"), ("combatarmor_torso", "CombatMetal_Torso", "CombatMetal"),
             ("combatarmor_torso", "CombatPouch_Torso", "CombatPouch"))
HEADER, DXGI_B8G8R8A8 = 148, 87
FLOOR, RANGE, WEAR = 0.045, 0.30, 0.12      # darkest level, how much of the vanilla brightness range stays, vanilla blended back
# The diffuse is a grey mask and the grey picks the palette column. Measured on the vanilla models: the hard
# plates (thigh and knee plates, arm plates, the chest and back plates) sit at grey 55 to 125; straps and the vest
# at 165 to 205, buckles at 241, pouches below 35. Plates get the frame's yellow, the rest stays graphite.
PLATE_LOW, PLATE_HIGH, FEATHER = 36.0, 132.0, 12.0
STRAP_FROM, STRAP_TO, STRAP_LOW_T = 150.0, 215.0, 0.30     # strap ramp: the grey range it spans and its darkest level (0 to 1)
YELLOW_DARK, YELLOW_BRIGHT = (96, 64, 10), (238, 206, 22)       # rust-brown to the frame's yellow (red, green, blue): the old plain ramp
# The yellow ramp with the frame's oxidation in it (owner: "some of the brownish oxidation"): dark brown, orange rust, ochre, mustard, yellow,
# bright yellow (t, red, green, blue). And a mild wobble in t with the grey, so the mask's fine wear shows as patches of rust against the
# yellow instead of one smooth gradient.
RAMP = ((0.00, 88, 46, 8), (0.14, 148, 80, 12), (0.34, 188, 124, 16), (0.58, 212, 166, 20), (0.82, 234, 198, 22), (1.00, 246, 216, 38))
WOBBLE = 0.10


def ramp(t):
    t = max(0.0, min(1.0, t))
    for (t0, *c0), (t1, *c1) in zip(RAMP[:-1], RAMP[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0)
            return [c0[k] + (c1[k] - c0[k]) * f for k in range(3)]
    return list(RAMP[-1][1:])


def wobble(grey):
    return math.sin(grey * 0.83) * 0.6 + math.sin(grey * 2.17 + 1.3) * 0.4


def graphite(b, g, r):
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    level = FLOOR + RANGE * lum
    new = (level * 1.06, level, level * 0.97)                  # blue, green, red: a faintly cool graphite
    old = (b, g, r)
    return tuple(max(0, min(255, round(255 * new[k] * (1 - WEAR) + old[k] * WEAR))) for k in range(3))


def shade(b, g, r, grey, high=PLATE_HIGH):
    """One palette entry (blue, green, red) at grey level `grey` (0 to 255): graphite, or yellow in the plate band."""
    dark = graphite(b, g, r)
    edge = lambda x: max(0.0, min(1.0, x))
    w = edge((grey - (PLATE_LOW - FEATHER)) / FEATHER) * edge(((high + FEATHER) - grey) / FEATHER)
    if w <= 0:
        return dark
    t = edge((grey - PLATE_LOW) / (PLATE_HIGH - PLATE_LOW)) ** 0.8      # the plates' ramp: rust-brown up to bright yellow
    if high > PLATE_HIGH and grey > PLATE_HIGH:
        # straps, belt and buckles (grey about 150 to 245): their own ramp, so the mask's wear shows as dirt, not flat yellow
        strap = STRAP_LOW_T + (1.0 - STRAP_LOW_T) * edge((grey - STRAP_FROM) / (STRAP_TO - STRAP_FROM))
        t = 1.0 + (strap - 1.0) * edge((grey - PLATE_HIGH) / (STRAP_FROM - PLATE_HIGH))     # blends in from the plates' top
    yellow = ramp(t + WOBBLE * wobble(grey))      # r, g, b: rust to yellow, with mottling
    mixed = (yellow[2] * w + dark[0] * (1 - w), yellow[1] * w + dark[1] * (1 - w), yellow[0] * w + dark[2] * (1 - w))
    return tuple(max(0, min(255, round(c))) for c in mixed)


def pouch(b, g, r, grey):
    """Pouch fabric (dark grey) graphite; the snaps, caps and straps on it (lighter grey) in the game's own palette colours."""
    dark = graphite(b, g, r)
    w = max(0.0, min(1.0, (grey - POUCH_FABRIC) / POUCH_SPAN))
    return tuple(round(dark[k] * (1 - w) + (b, g, r)[k] * w) for k in range(3))


def levels(width, height, count):
    out, w, h = [], width, height
    for _ in range(count):
        out.append((w, h))
        w, h = max(1, w // 2), max(1, h // 2)
    return out


def main():
    root, out = sys.argv[1:3]
    dds = open(os.path.join(root, "textures/armor/combatarmor/combatarmor_palette_d.dds"), "rb").read()
    if struct.unpack_from("<I", dds, 128)[0] != DXGI_B8G8R8A8:
        raise SystemExit("FAIL: the palette is not uncompressed B8G8R8A8")
    height, width, mips = struct.unpack_from("<I", dds, 12)[0], struct.unpack_from("<I", dds, 16)[0], struct.unpack_from("<I", dds, 28)[0]
    os.makedirs(os.path.join(out, "Textures/Assault"), exist_ok=True)
    for name, high in PALETTES.items():
        body = bytearray(dds[HEADER:])
        at = 0
        for w, h in levels(width, height, mips):          # every mip level: the column says which grey it stands for
            for y in range(h):
                for x in range(w):
                    grey = 255.0 * (x + 0.5) / w
                    body[at:at + 3] = bytes(pouch(*body[at:at + 3], grey) if high is None else shade(*body[at:at + 3], grey, high))
                    at += 4
        if at != len(body):
            raise SystemExit("FAIL: palette size %d does not match its mips (%d)" % (len(body), at))
        open(os.path.join(out, "Textures/Assault/%s_palette.dds" % name), "wb").write(dds[:HEADER] + bytes(body))
    old = struct.pack("<I", len(OLD) + 1) + OLD + b"\0"
    os.makedirs(os.path.join(out, "Materials/Assault"), exist_ok=True)
    for source, target, palette in MATERIALS:
        new = ("Assault/%s_palette.dds" % palette).encode()
        bgsm = open(os.path.join(root, "materials/armor/combat/%s.bgsm" % source), "rb").read()
        if bgsm.count(old) != 1:
            raise SystemExit("FAIL: the palette string is not in %s exactly once" % source)
        open(os.path.join(out, "Materials/Assault/%s.bgsm" % target), "wb").write(
            bgsm.replace(old, struct.pack("<I", len(new) + 1) + new + b"\0"))
    print("wrote %d palettes and %d materials under %s" % (len(PALETTES), len(MATERIALS), out))


if __name__ == "__main__":
    main()

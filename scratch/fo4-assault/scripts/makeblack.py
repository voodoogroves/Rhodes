#!/usr/bin/env python3
"""Make the stealth set's plain dark material and its three one-colour textures. Standard library.

  python3 -I makeblack.py MODDIR

Reads MODDIR/Materials/Assault/CombatShadow_Leg.bgsm and MODDIR/Textures/Assault/CombatShadow_palette.dds (made by makeshadow.py) and writes
MODDIR/Materials/Assault/AssaultBlack_Leg.bgsm plus MODDIR/Textures/Assault/AssaultBlack_d.dds, AssaultFlat_n.dds, AssaultGloss_s.dds.
The material is the shadow-palette combat leg material with its three texture paths pointed at 4 x 4 solid textures: a near-black grey diffuse
(the shadow palette turns it graphite), a flat normal and a weak, satin specular (the first try, 230 gloss, came out chrome in game). Every vertex of the stealth models may then carry any UV.
This is a plain shape-test material (owner, 2026-12-03); a real finish comes later. Output is game-derived: keep it out of every repo."""
import os
import struct
import sys

SWAPS = (("Armor/CombatArmor/CombatArmor_Leg_d.dds", "Assault/AssaultBlack_d.dds", (15, 15, 15, 255)),     # blue, green, red, alpha: grey 15 picks a near-black column of the shadow palette
         ("Armor/CombatArmor/CombatArmor_Leg_n.dds", "Assault/AssaultFlat_n.dds", (255, 128, 128, 255)),
         ("Armor/CombatArmor/CombatArmor_Leg_s.dds", "Assault/AssaultGloss_s.dds", (0, 90, 40, 255)))
HEADER = 148


def main():
    mod = sys.argv[1]
    palette = open(os.path.join(mod, "Textures/Assault/CombatShadow_palette.dds"), "rb").read()
    bgsm = open(os.path.join(mod, "Materials/Assault/CombatShadow_Leg.bgsm"), "rb").read()
    for old, new, colour in SWAPS:
        a = struct.pack("<I", len(old) + 1) + old.encode() + b"\0"
        if bgsm.count(a) != 1:
            raise SystemExit("FAIL: %s is not in the material exactly once" % old)
        bgsm = bgsm.replace(a, struct.pack("<I", len(new) + 1) + new.encode() + b"\0")
        head = bytearray(palette[:HEADER])
        struct.pack_into("<IIIII", head, 12, 4, 4, 16, 0, 1)         # height, width, pitch, depth, mip count
        open(os.path.join(mod, "Textures", new), "wb").write(bytes(head) + bytes(colour) * 16)
    open(os.path.join(mod, "Materials/Assault/AssaultBlack_Leg.bgsm"), "wb").write(bgsm)
    print("wrote AssaultBlack_Leg.bgsm and three solid textures under", mod)


if __name__ == "__main__":
    main()

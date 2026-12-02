#!/usr/bin/env python3
"""Build Assault.esp: six armor pieces of the Hydraulic frame, for console testing. Standard library.

  python3 -I buildplugin.py OUT.esp

A light plugin with Fallout4.esm as its only master. Each piece is an ARMO with its own ARMA that
points at a model from writeframe.py (Meshes\\Assault\\Armor\\<name>.nif). Stats and mod slots come
from the vanilla combat armor piece it is built over, read from the game at build time (so the
output is game-derived: keep it out of git): the same base resistance and weight, plus a small
frame bonus; the same keywords and the lining, size and legendary mod slots (not the material tier
or the paint, which would swap our model). Record IDs are fixed and never reused, because saves hold them.

Slots (first person flags, slot N = bit N-30): chest 41, left arm 42, right arm 43, left leg 44,
right leg 45, and the head frame on 54, the slot a hat took without hiding hair in game.
"""
import struct
import sys
from pathlib import Path

sys.path.insert(0, "/home/deck/Repos/Rhodes/scripts/esp")
from esp import records, edid  # noqa: E402

GAME = Path.home() / ".local/share/Steam/steamapps/common/Fallout 4/Data/Fallout4.esm"
ENERGY = 0x00060A81                      # damage type dtEnergy
RADIATION = 0x00060A85                   # dtRadiationExposure, what the vanilla radiation linings resist
# Built-in radiation resistance, about a third of the vanilla radiation lining (+15 torso, +10 limb) and
# fitting the Brotherhood's black plate and shielding (owner idea). Black, no logo, no paint slot.
RAD_RESIST = {41: 5, 42: 3, 43: 3, 44: 3, 45: 3, 54: 2}
DESCRIPTION = ("Assaultron-style hydraulic frame over sturdy combat plates, painted black in the "
               "Brotherhood manner: shielded against radiation.")
# keywords and attach points of the vanilla piece we do not copy: dog retrieval, the tutorial
# marker, the paint slot and its keyword, the naming rules keyword, and the material tier slot
SKIP_KEYWORDS = {0x0007820B, 0x0023D317, 0x0024A0F9, 0x00237E56}
KEEP_ATTACH = {0x00022821, 0x00182E5A, 0x001E32C8}     # ap_armor_Lining, ap_armor_Size, ap_Legendary

FORM_VERSION = 131
HUMAN = 0x00013746                       # RNAM: Human race
OTHER_RACES = (0x000EAFB6, 0x000E8D09, 0x0010BD65)    # as the Chinese Stealth addon lists
OBJECT_TYPE_ARMOR = 0x000F4AE9           # keyword
GROUND_MODEL = "Armor\\CombatArmor\\GO_Torso.nif"      # the vanilla combat chest on the ground
BOUNDS = bytes.fromhex("8bffe4ff8bff75001c007500")
PREVIEW = 0x00248D73                     # PTRN, as the Chinese Stealth armor
NO_HASHES = bytes.fromhex("0400000000000000000000000000000000000000")
BASE_ARMA, BASE_ARMO = 0x01000800, 0x01000810

# slot, name, model, the vanilla combat piece it follows (None: nothing to follow), frame bonus
PIECES = [
    (41, "Assault Hydraulic Chest", "AssaultFrameChest", "Armor_Combat_Torso", 4),
    (42, "Assault Hydraulic Left Arm", "AssaultFrameLeftArm", "Armor_Combat_ArmLeft", 2),
    (43, "Assault Hydraulic Right Arm", "AssaultFrameRightArm", "Armor_Combat_ArmRight", 2),
    (44, "Assault Hydraulic Left Leg", "AssaultFrameLeftLeg", "Armor_Combat_LegLeft", 2),
    (45, "Assault Hydraulic Right Leg", "AssaultFrameRightLeg", "Armor_Combat_LegRight", 2),
    (54, "Assault Hydraulic Head Frame", "AssaultFrameHead", None, 6),
]
ARMOR_BODY_PART_HEAD = 0x0010C418


def vanilla():
    want = {p[3] for p in PIECES if p[3]}
    found = {}
    for sig, fid, subs in records(str(GAME), {"ARMO"}):
        e = edid(subs)
        if e in want:
            found[e] = dict(subs)
    if set(found) != want:
        raise SystemExit("FAIL: vanilla pieces not found: %s" % (want - set(found)))
    return found


def sub(tag, data):
    return tag.encode() + struct.pack("<H", len(data)) + data


def text(tag, value):
    return sub(tag, value.encode("ascii") + b"\0")


def record(tag, formid, body, flags=0):
    return tag.encode() + struct.pack("<IIIIHH", len(body), flags, formid, 0, FORM_VERSION, 0) + body


def group(tag, records):
    body = b"".join(records)
    return b"GRUP" + struct.pack("<I4sIII", len(body) + 24, tag.encode(), 0, 0, 0) + body


def arma(i, slot, model):
    path = "Assault\\Armor\\%s.nif" % model
    body = b"".join([
        text("EDID", "AssaultHydraulicAddon%d" % i),
        sub("BOD2", struct.pack("<I", 1 << (slot - 30))),
        sub("RNAM", struct.pack("<I", HUMAN)),
        sub("DNAM", bytes.fromhex("000000000200001700000000")),
        text("MOD2", path), sub("MO2T", NO_HASHES),     # male
        text("MOD3", path), sub("MO3T", NO_HASHES),     # female
        b"".join(sub("MODL", struct.pack("<I", r)) for r in OTHER_RACES),
    ])
    return record("ARMA", BASE_ARMA + i, body)


def armo(i, slot, name, base, bonus, parts):
    if base:
        rating = struct.unpack_from("<H", parts["FNAM"], 0)[0] + bonus
        value, weight, _ = struct.unpack("<ifi", parts["DATA"])
        keywords = [k for k in struct.unpack("<%dI" % (len(parts["KWDA"]) // 4), parts["KWDA"]) if k not in SKIP_KEYWORDS]
        attach = [k for k in struct.unpack("<%dI" % (len(parts["APPR"]) // 4), parts["APPR"]) if k in KEEP_ATTACH]
        value += 40
    else:
        rating, value, weight = bonus, 60, 1.0
        keywords, attach = [OBJECT_TYPE_ARMOR, ARMOR_BODY_PART_HEAD], []
    body = b"".join([
        text("EDID", "AssaultHydraulic%d" % i),
        sub("OBND", BOUNDS),
        sub("PTRN", struct.pack("<I", PREVIEW)),
        text("FULL", name),
        text("MOD2", GROUND_MODEL),
        sub("BOD2", struct.pack("<I", 1 << (slot - 30))),
        sub("RNAM", struct.pack("<I", HUMAN)),
        sub("KSIZ", struct.pack("<I", len(keywords))), sub("KWDA", struct.pack("<%dI" % len(keywords), *keywords)),
        text("DESC", DESCRIPTION),
        sub("INDX", struct.pack("<H", 0)), sub("MODL", struct.pack("<I", BASE_ARMA + i)),
        sub("DATA", struct.pack("<ifi", value, weight, 0)),
        sub("FNAM", struct.pack("<HHI", rating, 0, 0)),
        sub("DAMA", struct.pack("<II", ENERGY, rating)),
        sub("DAMA", struct.pack("<II", RADIATION, RAD_RESIST[slot])),
        sub("APPR", struct.pack("<%dI" % len(attach), *attach)) if attach else b"",
    ])
    print("%-30s resist %2d (vanilla %s + %d), radiation %d, value %d, weight %.1f, %d keywords, %d mod slots" % (
        name, rating, base or "none", bonus, RAD_RESIST[slot], value, weight, len(keywords), len(attach)))
    return record("ARMO", BASE_ARMO + i, body)


def build():
    base = vanilla()
    armas = [arma(i, slot, model) for i, (slot, _, model, _, _) in enumerate(PIECES)]
    armos = [armo(i, slot, name, vanilla_edid, bonus, base.get(vanilla_edid))
             for i, (slot, name, _, vanilla_edid, bonus) in enumerate(PIECES)]
    groups = [("ARMO", armos), ("ARMA", armas)]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, r) for tag, r in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "wb") as f:
        f.write(build())
    print(sys.argv[1])

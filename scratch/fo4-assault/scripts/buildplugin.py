#!/usr/bin/env python3
"""Build Assault.esp: six armor pieces of the Hydraulic frame, for console testing. Standard library.

  python3 -I buildplugin.py OUT.esp

A light plugin with Fallout4.esm, DLCCoast.esm (for the Marine wetsuit's own body and gloves addons) and DLCRobot.esm (the recipe's unlock) as masters.
**One suit** (owner, 2026-12-02): a single full-body armor record, like the Mechanist outfit, that lists the wetsuit's body and gloves
addons and our five (chest, both arms, both legs); the head frame is part of it too (slot 54, hair stays). The old piece
records stay in the file as non-playable, because saves may hold them. Each piece is an ARMO with its own ARMA that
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
SUIT_DESCRIPTION = ("A full-body Assaultron-style exosuit: a hydraulic frame and head frame over sturdy combat plates and the Marine wetsuit, "
                    "in worn yellow, shielded against radiation.")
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
BASE_ARMA, BASE_ARMO = 0x03000800, 0x03000810       # the top byte is our own file's number: three masters now
COAST = Path.home() / ".local/share/Steam/steamapps/common/Fallout 4/Data/DLCCoast.esm"
WETSUIT_ADDONS = (0x0103A553, 0x0103A554)          # DLC03_AACombatUnderArmorBody and ...Gloves: Far Harbor's own addons
WETSUIT_GROUND = "DLC03\\Armor\\CombatUnderArmor\\OutfitGO.nif"
NON_PLAYABLE = 0x00000004                          # record flag
SUIT_NAME = "Assault Frame - Hydraulic"
RECIPE = 0x03000825
# The recipe (owner, 2026-12-02): at the chemistry station, six Hydraulic parts (head, chest, two arms, two legs: 8 steel, 8 rubber, 8 ceramic,
# 4 adhesive each, as the robot workbench asks) plus the scrap of a sturdy combat set (28 steel, 28 leather, 24 cloth, 12 adhesive). Locked as
# vanilla locks the Hydraulic Assaultron parts: the finale-quest global and Armorer rank 4.
C_STEEL, C_RUBBER, C_CERAMIC, C_ADHESIVE, C_LEATHER, C_CLOTH = 0x1FABD, 0x1FAB9, 0x1FA9A, 0x1FAA5, 0x1FAAE, 0x1223C7
RECIPE_COMPONENTS = ((C_STEEL, 48 + 28), (C_RUBBER, 48), (C_CERAMIC, 48), (C_ADHESIVE, 24 + 12), (C_LEATHER, 28), (C_CLOTH, 24))
WORKBENCH_CHEMLAB, RECIPE_UTILITY = 0x102158, 0x6980C
GLOBAL_HYDRAULIC = 0x0200DE32            # co_DLC01Bot_Torso_Assaultron_Armor_Construction_Global (DLCRobot.esm, our third master); set by quest DLC01MQ05
PERK_ARMORER_4 = 0x0004B256              # Armorer03, the fourth rank

# Owner's call (2026-12-02): the whole suit is 225 / 225 / 75 (damage, energy, radiation): the wetsuit with ballistic weave (+150)
# under sturdy combat armor in the Brotherhood paint (75 radiation), not itself weave-able (no weave keyword, no tier slot).
SUIT_RATING, SUIT_RADIATION = 225, 75
SUIT_WEIGHT = 34.0       # a full sturdy combat set is about 30 (owner: match it or more), plus the wetsuit (2) and the frame
# Built-in capabilities: the equivalent of 2x Fortifying (Strength and Endurance +2 each), 2x Acrobat's (falling damage 100, as the
# Captain Cosmos space suit does), jump height (the Moon Boots' top, 2.5), 3x Strengthened, 1x Weighted, 1x Dense.
JUMP_MAGNITUDE = 2.5
AP_SYSTEMS, MGEF_JUMP, ENCH_JUMP, ENCH_FALL, OMOD_SYSTEMS = (0x03000820 + k for k in range(5))
STRENGTH, ENDURANCE, FALLING_DAMAGE_MOD, REDUCE_LIMB_DAMAGE, IGNORE_ARMOR_AV, JUMP_HEIGHT_AV = 0x2C2, 0x2C4, 0x0BA43D, 0x0BA43E, 0x245BA4, 0x249E95
ENCH_STRENGTHENED, KW_STRENGTHENED = 0x0BA431, 0x1FE35B     # mod_Lining_ReinforcedLimbs_Enchantment, dn_HasLining_ResistanceLimbDamage
ENCH_WEIGHTED, KW_WEIGHTED = 0x245B9F, 0x245B9E             # enchArmorIgnoreArmorMod, dn_HasLining_IgnoreArmor
ENCH_DENSE, KW_DENSE = 0x245B03, 0x245B02                   # enchArmorExplosion2Mod, dn_HasLining_Explosion2
MGEF_FALLING = 0x183314                                     # ArmorFallingEffect
TARGET_KEYWORD = 0x00121FBD                                 # ma_armor_Combat_Torso: the keyword the suit carries and the mod targets
CONSTANT_ENIT = bytes.fromhex("000000000000000000000000000000000000000006000000000000000000000000000000")      # a constant-effect enchantment, as the vanilla ones
# the value-modifier effect on JumpHeightMult (the CC Moon Boots' own effect data, with that actor value)
JUMP_DATA = bytes.fromhex("02020004000000000000000000000000000000000000ffff0000000000000000000000000000000000000000000000000000000000000000000000000000000000000000959e2400000000000000000000000000000000000000000000000000000000000000000000000000000000000000803f000000000000000000000000000000000000000000000000010000000000000000000000")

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


def piece_stats(slot, base, bonus, parts):
    """The numbers and keywords of one piece, from the vanilla combat piece it follows (or plain for the head frame)."""
    if base:
        rating = struct.unpack_from("<H", parts["FNAM"], 0)[0] + bonus
        value, weight, _ = struct.unpack("<ifi", parts["DATA"])
        keywords = [k for k in struct.unpack("<%dI" % (len(parts["KWDA"]) // 4), parts["KWDA"]) if k not in SKIP_KEYWORDS]
        attach = [k for k in struct.unpack("<%dI" % (len(parts["APPR"]) // 4), parts["APPR"]) if k in KEEP_ATTACH]
        value += 40
    else:
        rating, value, weight = bonus, 60, 1.0
        keywords, attach = [OBJECT_TYPE_ARMOR, ARMOR_BODY_PART_HEAD], []
    return {"rating": rating, "value": value, "weight": weight, "keywords": keywords, "attach": attach, "rad": RAD_RESIST[slot]}


def armo(i, slot, name, base, bonus, parts, flags=0):
    st = piece_stats(slot, base, bonus, parts)
    rating, value, weight, keywords, attach = st["rating"], st["value"], st["weight"], st["keywords"], st["attach"]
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
        sub("DAMA", struct.pack("<IIII", ENERGY, rating, RADIATION, RAD_RESIST[slot])),      # one record holds every pair
        sub("APPR", struct.pack("<%dI" % len(attach), *attach)) if attach else b"",
    ])
    print("%-30s resist %2d (vanilla %s + %d), radiation %d, value %d, weight %.1f, %d keywords, %d mod slots" % (
        name, rating, base or "none", bonus, RAD_RESIST[slot], value, weight, len(keywords), len(attach)))
    return record("ARMO", BASE_ARMO + i, body, flags)


def wetsuit_slots():
    """The slots the Marine wetsuit's body and gloves addons occupy, read from Far Harbor."""
    mask = 0
    found = 0
    for sig, fid, subs in records(str(COAST), {"ARMA"}):
        if fid in WETSUIT_ADDONS:
            mask |= struct.unpack_from("<I", dict(subs)["BOD2"], 0)[0]
            found += 1
    if found != len(WETSUIT_ADDONS):
        raise SystemExit("FAIL: the wetsuit addons were not found in DLCCoast.esm")
    return mask


def suit_armo(stats, wet_mask):
    """The one suit: our chest, arms and legs added up, wearing the Marine wetsuit's own body and gloves under them."""
    mask = wet_mask
    for slot in (41, 42, 43, 44, 45, 54):
        mask |= 1 << (slot - 30)
    rating, rad = SUIT_RATING, SUIT_RADIATION
    value = sum(s["value"] for s in stats) + 240
    weight = SUIT_WEIGHT
    keywords, attach = stats[0]["keywords"], stats[0]["attach"]       # the chest's: the torso mod keywords and slots
    addons = [BASE_ARMA + k for k in range(6)] + list(WETSUIT_ADDONS)       # our five, the head frame (slot 54, leaves the hair), the wetsuit
    body = b"".join([
        text("EDID", "AssaultHydraulicSuit"),
        sub("OBND", BOUNDS),
        sub("PTRN", struct.pack("<I", PREVIEW)),
        text("FULL", SUIT_NAME),
        text("MOD2", WETSUIT_GROUND),
        sub("BOD2", struct.pack("<I", mask)),
        sub("RNAM", struct.pack("<I", HUMAN)),
        sub("KSIZ", struct.pack("<I", len(keywords))), sub("KWDA", struct.pack("<%dI" % len(keywords), *keywords)),
        text("DESC", SUIT_DESCRIPTION),
        b"".join(sub("INDX", struct.pack("<H", 0)) + sub("MODL", struct.pack("<I", a)) for a in addons),
        sub("DATA", struct.pack("<ifi", value, weight, 0)),
        sub("FNAM", struct.pack("<HHI", rating, 0, 0)),
        sub("DAMA", struct.pack("<IIII", ENERGY, rating, RADIATION, rad)),      # one record holds every pair
        sub("APPR", struct.pack("<%dI" % (len(attach) + 1), *attach, AP_SYSTEMS)),      # the slots we keep, and the one the built-in mod attaches to
        # the default object template: one combination (the default one) that includes our systems mod
        sub("OBTE", struct.pack("<I", 1)), sub("OBTF", b""), text("FULL", "Hydraulic Systems"),
        sub("OBTS", struct.pack("<II", 1, 0) + bytes(4) + bytes.fromhex("ffff01000000") + struct.pack("<IBBB", OMOD_SYSTEMS, 0, 0, 1)),
        sub("STOP", b""),
    ])
    print("%-30s resist %d, radiation %d, value %d, weight %.1f, slots %s" % (
        SUIT_NAME, rating, rad, value, weight, [i + 30 for i in range(32) if mask >> i & 1]))
    return record("ARMO", BASE_ARMO + 0, body)


def keyword_ap():
    return record("KYWD", AP_SYSTEMS, b"".join([text("EDID", "ap_Assault_Systems"), sub("CNAM", bytes.fromhex("ffff0000")),
                                               text("DNAM", "Built-in systems of the Assault Hydraulic Suit."),
                                               sub("TNAM", struct.pack("<I", 2)), text("FULL", "Systems")]))


def mgef_jump():
    return record("MGEF", MGEF_JUMP, b"".join([text("EDID", "AssaultHydraulicJumpEffect"), text("FULL", "Hydraulic Jump Assist"),
                                              sub("DATA", JUMP_DATA), sub("SNDD", b""), text("DNAM", "Increases jump height.")]))


def ench(formid, edid_, name, mgef, magnitude):
    return record("ENCH", formid, b"".join([text("EDID", edid_), text("FULL", name), sub("ENIT", CONSTANT_ENIT),
                                           sub("EFID", struct.pack("<I", mgef)), sub("EFIT", struct.pack("<fII", magnitude, 0, 0))]))


def omod_systems():
    """One default mod holding every built-in capability: the properties the vanilla legendary and lining mods use, added together."""
    props = []
    form = lambda index, formid: props.append(struct.pack("<III", 4, 2, index) + struct.pack("<II", formid, 0x1B8) + bytes(4))      # formid, then the 0x1b8 vanilla mods carry
    value = lambda formid, number: props.append(struct.pack("<III", 6, 2, 10) + struct.pack("<If", formid, number) + bytes(4))     # an actor value, added
    for e in (ENCH_JUMP, ENCH_FALL, ENCH_STRENGTHENED, ENCH_WEIGHTED, ENCH_DENSE):
        form(0, e)
    for k in (KW_STRENGTHENED, KW_WEIGHTED, KW_DENSE):
        form(3, k)
    for av, number in ((STRENGTH, 2.0), (ENDURANCE, 2.0), (FALLING_DAMAGE_MOD, 100.0), (REDUCE_LIMB_DAMAGE, 60.0), (IGNORE_ARMOR_AV, 10.0)):
        value(av, number)
    data = struct.pack("<II", 0, len(props)) + bytes(2) + b"ARMO" + bytes(2) + struct.pack("<III", AP_SYSTEMS, 0, 0) + b"".join(props)
    return record("OMOD", OMOD_SYSTEMS, b"".join([
        text("EDID", "AssaultHydraulicSystems"), text("FULL", "Hydraulic Systems"),
        text("DESC", "Strength and Endurance +2, no falling damage, higher jumps, and limb, armor-piercing and explosion linings."),
        sub("DATA", data), sub("MNAM", struct.pack("<I", TARGET_KEYWORD))]))


def recipe():
    cond_global = bytes.fromhex("000000000000803f4a000000") + struct.pack("<I", GLOBAL_HYDRAULIC) + bytes.fromhex("000000000000000000000000ffffffff")
    cond_perk = bytes.fromhex("000000000000803fc001000056b20400000000000200000014000000ffffffff")
    assert len(cond_global) == 32 and len(cond_perk) == 32 and struct.unpack_from("<I", cond_perk, 12)[0] == PERK_ARMORER_4
    return record("COBJ", RECIPE, b"".join([
        text("EDID", "co_AssaultHydraulicSuit"),
        sub("FVPA", b"".join(struct.pack("<II", c, n) for c, n in RECIPE_COMPONENTS)),
        text("DESC", "Build the Assaultron Hydraulic frame over a sturdy combat set and the Marine wetsuit."),
        sub("CTDA", cond_global), sub("CTDA", cond_perk),
        sub("CNAM", struct.pack("<I", BASE_ARMO)), sub("BNAM", struct.pack("<I", WORKBENCH_CHEMLAB)),
        sub("FNAM", struct.pack("<I", RECIPE_UTILITY)), sub("INTV", struct.pack("<HH", 1, 0))]))


def build():
    base = vanilla()
    armas = [arma(i, slot, model) for i, (slot, _, model, _, _) in enumerate(PIECES)]
    stats = [piece_stats(slot, vanilla_edid, bonus, base.get(vanilla_edid)) for slot, _, _, vanilla_edid, bonus in PIECES]
    # item 0 is now the whole suit, head frame included (owner, 2026-12-02); items 1 to 5 stay as non-playable records (saves may hold them)
    armos = [suit_armo(stats, wetsuit_slots())]
    for i, (slot, name, _, vanilla_edid, bonus) in enumerate(PIECES):
        if i == 0:
            continue
        armos.append(armo(i, slot, name, vanilla_edid, bonus, base.get(vanilla_edid), NON_PLAYABLE))
    groups = [("KYWD", [keyword_ap()]), ("MGEF", [mgef_jump()]),
              ("ENCH", [ench(ENCH_JUMP, "AssaultHydraulicJump", "Hydraulic Jump Assist", MGEF_JUMP, JUMP_MAGNITUDE),
                        ench(ENCH_FALL, "AssaultHydraulicFall", "Hydraulic Shock Absorbers", MGEF_FALLING, 100.0)]),
              ("ARMO", armos), ("ARMA", armas), ("OMOD", [omod_systems()]), ("COBJ", [recipe()])]
    count = sum(len(r) for _, r in groups) + len(groups)
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x900)), text("CNAM", "voodoogroves"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8)),
        text("MAST", "DLCCoast.esm"), sub("DATA", bytes(8)),
        text("MAST", "DLCRobot.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, r) for tag, r in groups)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], "wb") as f:
        f.write(build())
    print(sys.argv[1])

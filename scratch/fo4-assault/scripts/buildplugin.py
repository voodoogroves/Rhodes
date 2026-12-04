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
import os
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
FRAME_GROUND = "Assault\\AssaultFrameGO.nif"          # the modular frame's ground and workbench model (make_ground.py): the headless Assaultron body and factory plates
NON_PLAYABLE = 0x00000004                          # record flag
SUIT_NAME = "Assault Frame - Hydraulic"
STEALTH_ARMA, STEALTH_ARMO = 0x03000806, 0x03000816       # the stealth set (owner, 2026-12-03): next free IDs, two each for the legs so far
# slot, name, model, the vanilla combat piece it follows, frame bonus. Worn over any underarmor; each leg is its own piece.
STEALTH_PIECES = [
    (44, "Assaultron Stealth Left Leg", "StealthLegLeft", "Armor_Combat_LegLeft", 2),
    (45, "Assaultron Stealth Right Leg", "StealthLegRight", "Armor_Combat_LegRight", 2),
]
CHASSIS_ARMA, CHASSIS_ARMO = 0x03000808, 0x03000818       # the Assaultron chassis: the robot body as underarmor (body slot 33)
SUIT_BOUND_DESCRIPTION = "An Assaultron's own metal body with its factory armor plating, one suit: torso, arms and legs. The stealth frame."
CHASSIS_DESCRIPTION = "An Assaultron's own metal body, worn as underarmor: torso, arms and legs. The stealth frame."
STEALTH_DESCRIPTION = "Assaultron metal legs worn close to the body: thigh, open knee with a dome pod, wrapped shin and a raised heel. Test model."
# Paint (owner, 2026-12-03): the Automatron workbench's own colours on the frame and plates. A colour is a material-swap record (MSWP) in DLCRobot.esm
# that maps the part's own material to a remap material; the armor property is MaterialSwaps (index 13), add. Our own attach point and target keyword, so
# vanilla paint and material mods never swap our models. IDs: keywords 0x03000826 and 27, the 18 mods from 0x03000828, their recipes from 0x0300083A.
AP_PAINT, MA_PAINT, OMOD_PAINT, COBJ_PAINT = 0x03000826, 0x03000827, 0x03000828, 0x0300083A
ROBOT_MSWP = 0x02000000       # DLCRobot.esm is our third master: its records start 02
PAINTS = (("Original", "Original Finish", None, "The plating as it comes: the game's own dark weathered metal."),
          ("NoPaint", "No Paint", 0x00FE64, "The workbench's unpainted look."),
          ("GrayDk", "Dark Gray Paint", 0x00AE2D, ""), ("Brown", "Brown Paint", 0x00AE2C, ""), ("Black", "Black Paint", 0x00AE2B, ""),
          ("GreenDk", "Dark Green Paint", 0x00AE27, ""), ("Pink", "Pink Paint", 0x0103CA, ""), ("Yellow", "Yellow Paint", 0x00AE37, ""),
          ("White", "White Paint", 0x00AE29, ""), ("Red", "Red Paint", 0x00AE35, ""), ("Orange", "Orange Paint", 0x00AE34, ""),
          ("Manila", "Manila Paint", 0x00AE31, ""), ("Gray", "Gray Paint", 0x00AE30, ""), ("GreenOlive", "Olive Green Paint", 0x00AE2E, ""),
          ("BlueLt", "Light Blue Paint", 0x00AE2F, ""), ("BlueDk", "Dark Blue Paint", 0x00AE32, ""), ("Blue", "Blue Paint", 0x00AE36, ""),
          ("Aqua", "Aqua Paint", 0x00AE33, ""))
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


def stealth_records(base):
    """The stealth set's pieces so far: an ARMA with a model each and a playable ARMO that follows the vanilla combat piece's stats."""
    out_arma, out_armo = [], []
    for i, (slot, name, model, vanilla_edid, bonus) in enumerate(STEALTH_PIECES):
        st = piece_stats(slot, vanilla_edid, bonus, base[vanilla_edid])
        rating, keywords, attach = st["rating"], st["keywords"], st["attach"]
        path = "Assault\\Armor\\%s.nif" % model
        out_arma.append(record("ARMA", STEALTH_ARMA + i, b"".join([
            text("EDID", "AssaultStealthAddon%d" % i), sub("BOD2", struct.pack("<I", 1 << (slot - 30))), sub("RNAM", struct.pack("<I", HUMAN)),
            sub("DNAM", bytes.fromhex("000000000200001700000000")),
            text("MOD2", path), sub("MO2T", NO_HASHES), text("MOD3", path), sub("MO3T", NO_HASHES),
            b"".join(sub("MODL", struct.pack("<I", r)) for r in OTHER_RACES)])))
        out_armo.append(record("ARMO", STEALTH_ARMO + i, flags=NON_PLAYABLE, body=b"".join([
            text("EDID", "AssaultStealth%d" % i), sub("OBND", BOUNDS), sub("PTRN", struct.pack("<I", PREVIEW)), text("FULL", name),
            text("MOD2", GROUND_MODEL), sub("BOD2", struct.pack("<I", 1 << (slot - 30))), sub("RNAM", struct.pack("<I", HUMAN)),
            sub("KSIZ", struct.pack("<I", len(keywords))), sub("KWDA", struct.pack("<%dI" % len(keywords), *keywords)),
            text("DESC", STEALTH_DESCRIPTION),
            sub("INDX", struct.pack("<H", 0)), sub("MODL", struct.pack("<I", STEALTH_ARMA + i)),
            sub("DATA", struct.pack("<ifi", st["value"], st["weight"], 0)), sub("FNAM", struct.pack("<HHI", rating, 0, 0)),
            sub("DAMA", struct.pack("<IIII", ENERGY, rating, RADIATION, st["rad"])),
            sub("APPR", struct.pack("<%dI" % len(attach), *attach)) if attach else b""])))
        print("%-30s resist %2d (vanilla %s + %d), radiation %d, value %d, weight %.1f" % (name, rating, vanilla_edid, bonus, st["rad"], st["value"], st["weight"]))
    return out_arma, out_armo


# the base plates over the frame (owner, 2026-12-03): the game's factory Assaultron armor, one piece each; colour variants come later
PLATE_ARMA, PLATE_ARMO = 0x03000809, 0x03000819
PLATES = [
    (41, "Assault Plate - Chest", "AssaultPlateChest", "Armor_Combat_Torso", 4),
    (42, "Assault Plate - Left Arm", "AssaultPlateArmLeft", "Armor_Combat_ArmLeft", 2),
    (43, "Assault Plate - Right Arm", "AssaultPlateArmRight", "Armor_Combat_ArmRight", 2),
    (44, "Assault Plate - Left Leg", "AssaultPlateLegLeft", "Armor_Combat_LegLeft", 2),
    (45, "Assault Plate - Right Leg", "AssaultPlateLegRight", "Armor_Combat_LegRight", 2),
]
PLATE_DESCRIPTION = "Factory Assaultron armor plating, fitted over the Stealth Assault Frame."


def chassis_records(arma_id=CHASSIS_ARMA, armo_id=CHASSIS_ARMO, model="AssaultChassis", edid_="AssaultChassis", name="Assault Frame - Stealth", desc=None, flags=0,
                    plates=False, stats=(150, 6.0, 10, 5), extra_addons=(), extra_slots=(), gloves=None, systems=False):
    path = "Assault\\Armor\\%s.nif" % model
    arma = record("ARMA", arma_id, b"".join([
        text("EDID", edid_ + "Addon"), sub("BOD2", struct.pack("<I", 1 << 3)), sub("RNAM", struct.pack("<I", HUMAN)),
        sub("DNAM", bytes.fromhex("000000000200001700000000")),
        text("MOD2", path), sub("MO2T", NO_HASHES), text("MOD3", path), sub("MO3T", NO_HASHES),
        b"".join(sub("MODL", struct.pack("<I", r)) for r in OTHER_RACES)]))
    value, weight, rating, rad = stats
    mask = wetsuit_slots()
    for slot in extra_slots:
        mask |= 1 << (slot - 30)
    if plates:                                  # bound in (owner, 2026-12-03): the suit claims the plates' slots too, so no other armor layers on it
        for slot, *_ in PLATES:
            mask |= 1 << (slot - 30)
    armo = record("ARMO", armo_id, b"".join([
        text("EDID", edid_), sub("OBND", BOUNDS), sub("PTRN", struct.pack("<I", PREVIEW)), text("FULL", name),
        text("MOD2", WETSUIT_GROUND), sub("BOD2", struct.pack("<I", mask)), sub("RNAM", struct.pack("<I", HUMAN)),
        sub("KSIZ", struct.pack("<I", 3 if systems else 2)),
        sub("KWDA", struct.pack("<3I", OBJECT_TYPE_ARMOR, MA_PAINT, TARGET_KEYWORD) if systems else struct.pack("<2I", OBJECT_TYPE_ARMOR, MA_PAINT)),
        text("DESC", desc or CHASSIS_DESCRIPTION),
        sub("INDX", struct.pack("<H", 0)), sub("MODL", struct.pack("<I", arma_id)),
        sub("INDX", struct.pack("<H", 0)), sub("MODL", struct.pack("<I", gloves or WETSUIT_ADDONS[1])),      # the wetsuit's gloves (or ours)
        b"".join(sub("INDX", struct.pack("<H", 0)) + sub("MODL", struct.pack("<I", PLATE_ARMA + k)) for k in range(len(PLATES)) if plates),   # the five plates, bound in
        b"".join(sub("INDX", struct.pack("<H", 0)) + sub("MODL", struct.pack("<I", a)) for a in extra_addons),
        sub("DATA", struct.pack("<ifi", value, weight, 0)), sub("FNAM", struct.pack("<HHI", rating, 0, 0)),
        sub("DAMA", struct.pack("<IIII", ENERGY, rating, RADIATION, rad)),
        sub("APPR", struct.pack("<2I", AP_PAINT, AP_SYSTEMS) if systems else struct.pack("<I", AP_PAINT)),
        # the default object template: one combination that includes the built-in systems mod (as the old Hydraulic suit had)
        (sub("OBTE", struct.pack("<I", 1)) + sub("OBTF", b"") + text("FULL", "Hydraulic Systems")
         + sub("OBTS", struct.pack("<II", 1, 0) + bytes(4) + bytes.fromhex("ffff01000000") + struct.pack("<IBBB", OMOD_SYSTEMS, 0, 0, 1)) + sub("STOP", b"")) if systems else b""]), flags)
    return arma, armo


# The Hydraulic frame on the robot body (experiment, owner 2026-12-03): the Automatron Hydraulic parts mapped onto the body through a shared bone. A test suit:
# the robot body, the wetsuit gloves and five Hydraulic addons (chest with its back unit and waist ring, two arms, two legs). Head and hands left out.
HYDRA_ARMO, HYDRA_ARMA = 0x03000850, 0x03000851
HYDRA_DESCRIPTION = ("The Assaultron's Hydraulic frame on its own metal body: exposed pistons and hoses over the factory plating, in worn yellow, with built-in "
                     "strength, endurance and jump systems.")
HYDRA_PIECES = ((41, "AssaultHydraChest"), (42, "AssaultHydraArmLeft"), (43, "AssaultHydraArmRight"), (44, "AssaultHydraLegLeft"), (45, "AssaultHydraLegRight"))

# The Actuated frame (the lowest Automatron tier, `_01`; owner 2026-12-03): lean plating on the same body. Same shape as the Hydraulic, no built-in systems
# (paint only) for now; stats are placeholders to tune. IDs from 0x03000870: ARMO, six ARMA (five pieces and the body), the recipe.
ACTU_ARMO, ACTU_ARMA, ACTU_RECIPE = 0x03000870, 0x03000871, 0x03000877
ACTU_DESCRIPTION = "The Assaultron's lightest construction frame on its own metal body: a back pack, shoulder pads and leg panels over the factory plating."
ACTU_PIECES = ((41, "AssaultActuatedChest"), (42, "AssaultActuatedArmLeft"), (43, "AssaultActuatedArmRight"), (44, "AssaultActuatedLegLeft"), (45, "AssaultActuatedLegRight"))
ACTU_STATS = (500, 26.0, 120, 35)         # value, weight, damage and energy rating, radiation: placeholders
# six parts at the vanilla Actuated cost each (2 steel, 2 rubber, 2 ceramic, 1 adhesive)
ACTU_COMPONENTS = ((C_STEEL, 12), (C_RUBBER, 12), (C_CERAMIC, 12), (C_ADHESIVE, 6))


# The rough frames (owner, 2026-12-03): Wasteland plate tiers on the robot body, three picks. Looks only for now: placeholder stats, no recipe, no built-in systems.
# IDs: ARMO then six ARMA each, in steps of 16 from 0x03000880.
ROUGH_STATS = (400, 28.0, 100, 30)
ROUGH = (("Warmonger", "AssaultRough10", 0x03000880, "Spiked plating over the Assaultron's metal body, with a wide drum on the back: the top of the Wasteland plate tiers."),
         ("Merciless", "AssaultRough09", 0x03000890, "Ribbed plating and a boxy tank on the back over the Assaultron's metal body: the middle of the Wasteland plate tiers."),
         ("Primal", "AssaultRough01", 0x030008A0, "Flat shield plates and tubular leg cages over the Assaultron's metal body: the lowest, roughest Wasteland plating."),
         ("Devil", "AssaultDevil", 0x030008B0, "A scrap raider's patchwork over the Assaultron's metal body: mismatched shoulders and legs, as the Rust Devils wear."),
         ("Gorgon", "AssaultGorgon", 0x030008D0, "The Rust Devils' Gorgon kit over the Assaultron's metal body: serrated front, a wide spiked fan on the back, heavy arms and legs."),
         ("Fury", "AssaultFury", 0x030008E0, "The Gorgon's legs and Merciless arms with a closer-fitting spiked front and the fan-shaped back pulled in close: a mash-up of the best Wasteland plating."),
         ("Raider", "AssaultRaider", 0x030008C0, "Short shoulder caps, a narrow back plate and heavy shin plating over the Assaultron's metal body: a symmetric mix of Wasteland plating."))


def rough_records():
    armas, armos = [], []
    for name, pre, first, desc in ROUGH:
        pieces = ((41, pre + "Chest"), (42, pre + "ArmLeft"), (43, pre + "ArmRight"), (44, pre + "LegLeft"), (45, pre + "LegRight"))
        a, o = frame_records(first, first + 1, pieces, name, "Assault Frame - " + name, desc, ROUGH_STATS, False)
        armas += a
        armos.append(o)
    return armas, armos


def frame_records(armo_id, arma_id, pieces, tag, name, desc, stats, systems):
    """A frame on the robot body: one ARMA per piece model, the body's own addon last, and the bound ARMO."""
    armas = []
    for i, (slot, model) in enumerate(pieces):
        path = "Assault\\Armor\\%s.nif" % model
        armas.append(record("ARMA", arma_id + i, b"".join([
            text("EDID", "Assault%sAddon%d" % (tag, i)), sub("BOD2", struct.pack("<I", 1 << (slot - 30))), sub("RNAM", struct.pack("<I", HUMAN)),
            sub("DNAM", bytes.fromhex("000000000200001700000000")),
            text("MOD2", path), sub("MO2T", NO_HASHES), text("MOD3", path), sub("MO3T", NO_HASHES),
            b"".join(sub("MODL", struct.pack("<I", r)) for r in OTHER_RACES)])))
    body_arma, armo = chassis_records(arma_id + len(pieces), armo_id, "AssaultChassis", "Assault%sFrame" % tag, name, desc, 0, False, stats,
                                      [arma_id + i for i in range(len(pieces))], [sl for sl, _ in pieces], None, systems)
    armas.append(body_arma)             # this frame's own body addon, the same robot body model
    return armas, armo


def hydra_records():
    return frame_records(HYDRA_ARMO, HYDRA_ARMA, HYDRA_PIECES, "Hydra", "Assault Frame - Hydraulic", HYDRA_DESCRIPTION, (660, 34.0, SUIT_RATING, SUIT_RADIATION), True)


# The Voltaic frame (the heaviest Automatron tier, `_09`; owner 2026-12-04: "voltaic I for sure want"): coils, discs and a big back unit on the same body. Same shape as the
# Actuated: no built-in systems, placeholder stats, no recipe. Its glow (the animated effect shapes of the `_09` parts) is not built yet. IDs from 0x03000900.
VOLT_ARMO, VOLT_ARMA = 0x03000900, 0x03000901
VOLT_DESCRIPTION = "The Assaultron's heaviest construction frame on its own metal body: coils, discs and a large back unit over the factory plating."
VOLT_PIECES = ((41, "AssaultVoltaicChest"), (42, "AssaultVoltaicArmLeft"), (43, "AssaultVoltaicArmRight"), (44, "AssaultVoltaicLegLeft"), (45, "AssaultVoltaicLegRight"))
VOLT_STATS = (600, 30.0, 140, 40)         # value, weight, damage and energy rating, radiation: placeholders


# The Unarmored frame (owner, 2026-12-04): just the Assaultron's own body (the chassis model) and the player's gloves, no plates. It claims only the body's slots, so other armor can be
# worn over it; paint only, no systems. The stats are the chassis's own (150 / 6 / 10 / 5). IDs from 0x03000910.
UNARM_ARMO, UNARM_ARMA = 0x03000910, 0x03000911
UNARM_DESCRIPTION = "An Assaultron's own metal body, worn as underarmor: torso, arms and legs, with no plating."


def unarmored_records():
    return chassis_records(UNARM_ARMA, UNARM_ARMO, "AssaultChassis", "AssaultUnarmored", "Assault Frame - Unarmored", UNARM_DESCRIPTION, 0, False, (150, 6.0, 10, 5))


def voltaic_records():
    return frame_records(VOLT_ARMO, VOLT_ARMA, VOLT_PIECES, "Voltaic", "Assault Frame - Voltaic", VOLT_DESCRIPTION, VOLT_STATS, False)


def actuated_records():
    return frame_records(ACTU_ARMO, ACTU_ARMA, ACTU_PIECES, "Actuated", "Assault Frame - Actuated", ACTU_DESCRIPTION, ACTU_STATS, False)


# The lower-arm turn test suit (owner, 2026-12-03): the Hydraulic robot-body suit with the body's stub and sleeves, the gloves and the Hydraulic arm armor turned
# outward about the elbow (armturn.py), so the hands at rest clear the hip hardware. Its own addons and models; the hip hardware is as in the plain test suit.
TURN_ARMO, TURN_ARMA = 0x03000860, 0x03000861


def turn_records():
    def arma(i, edid_, slot_mask, model):
        path = "Assault\\Armor\\%s.nif" % model
        return record("ARMA", TURN_ARMA + i, b"".join([
            text("EDID", edid_), sub("BOD2", struct.pack("<I", slot_mask)), sub("RNAM", struct.pack("<I", HUMAN)),
            sub("DNAM", bytes.fromhex("000000000200001700000000")),
            text("MOD2", path), sub("MO2T", NO_HASHES), text("MOD3", path), sub("MO3T", NO_HASHES),
            b"".join(sub("MODL", struct.pack("<I", r)) for r in OTHER_RACES)]))
    # chest (0x851) and legs (0x854, 0x855) are the plain test suit's; the arms and the body and gloves are the turned ones
    extra = [HYDRA_ARMA + 0, TURN_ARMA + 2, TURN_ARMA + 3, HYDRA_ARMA + 3, HYDRA_ARMA + 4]
    body_arma, armo = chassis_records(TURN_ARMA + 0, TURN_ARMO, "AssaultChassisTurn", "AssaultHydraTurn", "Assault Frame - Hydraulic (robot body test, arm turn)",
                                      "The Hydraulic robot-body test with the lower arms turned out a little at the elbow.", 0, False, (660, 34.0, SUIT_RATING, SUIT_RADIATION),
                                      extra, [s for s, _ in HYDRA_PIECES], TURN_ARMA + 1)
    armas = [body_arma, arma(1, "AssaultTurnGlovesAddon", (1 << 4) | (1 << 5), "AssaultGlovesTurn"),
             arma(2, "AssaultTurnArmLeftAddon", 1 << 12, "AssaultHydraArmLeftTurn"), arma(3, "AssaultTurnArmRightAddon", 1 << 13, "AssaultHydraArmRightTurn")]
    return armas, armo


def plate_records(base, flags=0):
    armas, armos = [], []
    for i, (slot, name, model, vanilla_edid, bonus) in enumerate(PLATES):
        st = piece_stats(slot, vanilla_edid, bonus, base[vanilla_edid])
        rating, keywords, attach = st["rating"], st["keywords"] + [MA_PAINT], st["attach"] + [AP_PAINT]
        path = "Assault\\Armor\\%s.nif" % model
        armas.append(record("ARMA", PLATE_ARMA + i, b"".join([
            text("EDID", "AssaultPlateAddon%d" % i), sub("BOD2", struct.pack("<I", 1 << (slot - 30))), sub("RNAM", struct.pack("<I", HUMAN)),
            sub("DNAM", bytes.fromhex("000000000200001700000000")),
            text("MOD2", path), sub("MO2T", NO_HASHES), text("MOD3", path), sub("MO3T", NO_HASHES),
            b"".join(sub("MODL", struct.pack("<I", r)) for r in OTHER_RACES)])))
        armos.append(record("ARMO", PLATE_ARMO + i, b"".join([
            text("EDID", "AssaultPlate%d" % i), sub("OBND", BOUNDS), sub("PTRN", struct.pack("<I", PREVIEW)), text("FULL", name),
            text("MOD2", GROUND_MODEL), sub("BOD2", struct.pack("<I", 1 << (slot - 30))), sub("RNAM", struct.pack("<I", HUMAN)),
            sub("KSIZ", struct.pack("<I", len(keywords))), sub("KWDA", struct.pack("<%dI" % len(keywords), *keywords)),
            text("DESC", PLATE_DESCRIPTION),
            sub("INDX", struct.pack("<H", 0)), sub("MODL", struct.pack("<I", PLATE_ARMA + i)),
            sub("DATA", struct.pack("<ifi", st["value"], st["weight"], 0)), sub("FNAM", struct.pack("<HHI", rating, 0, 0)),
            sub("DAMA", struct.pack("<IIII", ENERGY, rating, RADIATION, st["rad"])),
            sub("APPR", struct.pack("<%dI" % len(attach), *attach)) if attach else b""]), flags))
        print("%-30s resist %2d (vanilla %s + %d), value %d, weight %.1f" % (name, rating, vanilla_edid, bonus, st["value"], st["weight"]))
    return armas, armos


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


def keyword(formid, edid_, kind, full=None):
    return record("KYWD", formid, b"".join([text("EDID", edid_), sub("CNAM", bytes.fromhex("ffff0000")), sub("TNAM", struct.pack("<I", kind))]
                                          + ([text("FULL", full)] if full else [])))


def paint_records():
    """The paint keywords, the 18 paint mods (a material swap each) and their free recipes."""
    kws = [keyword(AP_PAINT, "ap_Assault_Paint", 2, "Paint"), keyword(MA_PAINT, "ma_Assault_Paint", 5)]
    omods, cobjs = [], []
    for i, (edid_, name, mswp, desc) in enumerate(PAINTS):
        props = []
        if mswp is not None:
            props.append(struct.pack("<III", 4, 2, 13) + struct.pack("<II", ROBOT_MSWP | mswp, 441) + bytes(4))      # MaterialSwaps, add
        data = struct.pack("<II", 0, len(props)) + bytes(2) + b"ARMO" + bytes(2) + struct.pack("<III", AP_PAINT, 0, 0) + b"".join(props)
        omods.append(record("OMOD", OMOD_PAINT + i, b"".join([
            text("EDID", "AssaultPaint_" + edid_), text("FULL", name), text("DESC", desc or "Paints the Assaultron plating, as the robot workbench does."),
            sub("DATA", data), sub("MNAM", struct.pack("<I", MA_PAINT))])))
        cobjs.append(record("COBJ", COBJ_PAINT + i, b"".join([
            text("EDID", "co_AssaultPaint_" + edid_), sub("DESC", bytes(4)),     # free, as the robot workbench and power armor paints are
            
            sub("CNAM", struct.pack("<I", OMOD_PAINT + i)), sub("INTV", struct.pack("<HH", 1, 0))])))
    print("%d paint mods and recipes (first IDs %08X and %08X)" % (len(PAINTS), OMOD_PAINT, COBJ_PAINT))
    return kws, omods, cobjs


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


def recipe_actuated():
    """As vanilla gates the Actuated parts: the Hydraulic finale-quest global (the robot parts unlock), no perk."""
    cond_global = bytes.fromhex("000000000000803f4a000000") + struct.pack("<I", GLOBAL_HYDRAULIC) + bytes.fromhex("000000000000000000000000ffffffff")
    return record("COBJ", ACTU_RECIPE, b"".join([
        text("EDID", "co_AssaultActuatedFrame"),
        sub("FVPA", b"".join(struct.pack("<II", c, n) for c, n in ACTU_COMPONENTS)),
        text("DESC", "Build the Assaultron Actuated frame."),
        sub("CTDA", cond_global),
        sub("CNAM", struct.pack("<I", ACTU_ARMO)), sub("BNAM", struct.pack("<I", WORKBENCH_CHEMLAB)),
        sub("FNAM", struct.pack("<I", RECIPE_UTILITY)), sub("INTV", struct.pack("<HH", 1, 0))]))


def recipe():
    cond_global = bytes.fromhex("000000000000803f4a000000") + struct.pack("<I", GLOBAL_HYDRAULIC) + bytes.fromhex("000000000000000000000000ffffffff")
    cond_perk = bytes.fromhex("000000000000803fc001000056b20400000000000200000014000000ffffffff")
    assert len(cond_global) == 32 and len(cond_perk) == 32 and struct.unpack_from("<I", cond_perk, 12)[0] == PERK_ARMORER_4
    return record("COBJ", RECIPE, b"".join([
        text("EDID", "co_AssaultHydraulicSuit"),
        sub("FVPA", b"".join(struct.pack("<II", c, n) for c, n in RECIPE_COMPONENTS)),
        text("DESC", "Build the Assaultron Hydraulic frame."),
        sub("CTDA", cond_global), sub("CTDA", cond_perk),
        sub("CNAM", struct.pack("<I", HYDRA_ARMO)), sub("BNAM", struct.pack("<I", WORKBENCH_CHEMLAB)),
        sub("FNAM", struct.pack("<I", RECIPE_UTILITY)), sub("INTV", struct.pack("<HH", 1, 0))]))


# ---- The modular frame (owner, 2026-12-04) --------------------------------------------------------------------------------------------------------------------------------------
# ONE bound ARMO (slots 33 to 45) with workbench slots: **Armor** (each option swaps the whole visible frame by setting AddonIndex, as vanilla's Raider armor Size mods do, and adds
# DR / ER / RR, built-in effects and a cost; works in game: model, colours and resistances verified), **Paint** (the existing 18 colours) and five lining slots (Chest, Left Arm,
# Right Arm, Left Leg, Right Leg) whose options are clones of vanilla's METAL armor lining mods (their property lists, names, descriptions, costs and perk gates are read from the
# game at build time: the effects players already know, in our slots). Every option has a **loose mod** (a `miscmod_` item, as vanilla's mods have): removing a mod hands the item back
# and installing from it costs nothing again (owner: "switching back is all material costs again, not simply a mod install").
# IDs: ARMO 0x03000920, keywords 0x03000921 to 27, armor options 0x03000930 to 32 (recipes 0x03000950 to 52), lining mods from 0x03000A00, loose mods from 0x03000B00 (armor options
# first, linings from 0x03000B10), lining recipes from 0x03000C00. The old bound frames stay in the plugin for comparison in this prototype.
MODF_ARMO = 0x03000920
AP_ARMOR, AP_CHEST, AP_LARM, AP_RARM, AP_LLEG, AP_RLEG, MA_FRAME = (0x03000921 + k for k in range(7))
OMOD_ARMOR, OMOD_LINING, COBJ_MOD, COBJ_LINING = 0x03000930, 0x03000A00, 0x03000950, 0x03000C00
MISC_ARMOR, MISC_LINING = 0x03000B00, 0x03000B10
MODF_STATS = (150, 6.0, 10, 60)                     # value, weight, damage and energy rating, radiation: the bare frame (the chassis's own)
ENCH_CHAMELEON, KW_CHAMELEON = 0x001F4D16, 0x001F4D17          # ench_mod_LegendaryArmor_Chameleon, HasLegendary_Armor_Chameleon
MODF_DESCRIPTION = "An Assaultron's own metal body that takes armor, colour and lining mods at the armor workbench."
ASSAULT_BUILD = Path(os.environ.get("ASSAULT_BUILD", str(Path.home() / "Games/assault-build")))
# a loose mod item as vanilla's: a mod-crate model, the object-type-mod keyword, 20 caps and half a pound
LOOSE_OBND, LOOSE_PTRN, LOOSE_KEYWORD = bytes.fromhex("f2fffcff00000e0005000700"), 0x00248769, 0x00135C17
LOOSE_MODEL = "Props\\ModsPartBox\\ModCrate.nif"
LOOSE_MODT = bytes.fromhex("0400000004000000000000000200000001000000a694eaf564647300ccd97ad77ff8ec9664647300")
# The Armor options (owner, 2026-12-04: tiers.md is the spec). Each option: look group, Pip-Boy totals (the build subtracts the frame's own 10 / 10 / 60), weight added, value, effects cloned from
# vanilla's legendary armor mods (EFFECTS below), recipe parts and the two perks that gate it. The groups: 1 factory plates (Armored, Invader, Infiltrator), 2 Actuated, 3 Hydraulic, 4 Voltaic,
# 5 Merciless, 6 Devil, 7 Gorgon, 8 Fury, 9 Warmonger, 10 Grim (the Raider look). Effects that need our own records (bleed, poison, irradiate, energy damage, the Chinese suit's stealth, the EMP
# field) are not built yet. IDs are in this order: do not reorder (saves hold them); the first three were the prototype's.
FACTORY_ARMA = [0x03000809 + k for k in range(5)]
FRAME_BASE = (10, 10, 60)                     # damage, energy, radiation of the bare frame (tiers.md: Unarmored 10 / 10 / 60)
POISON_RESIST, POISON_DT = 25, 0x00060A84     # on the frame itself (owner): Poisoner's amount, the poison damage type
PERK = {("A", 1): 0x0004B254, ("A", 2): 0x0004B255, ("A", 3): 0x0004B256, ("A", 4): 0x001797EA, ("B", 1): 0x0004B253, ("B", 2): 0x0004B26A, ("B", 3): 0x000264D8,
        ("S", 1): 0x000264D9, ("S", 2): 0x000264DA, ("S", 3): 0x000264DB, ("S", 4): 0x0016578F, ("R", 1): 0x0004D889, ("R", 2): 0x00065E64, ("R", 3): 0x001ACF96}
C_SCREWS, C_COPPER, C_ALUMINUM = 0x3D294, 0x1FA9C, 0x1FA91
FACTORY_COMPS = ((C_STEEL, 24), (C_CERAMIC, 12), (C_ADHESIVE, 12), (C_RUBBER, 18))
VOLT_COMPS = ((C_STEEL, 24), (C_RUBBER, 24), (C_CERAMIC, 24), (C_ADHESIVE, 12))
def rough_arma(first): return [first + 1 + k for k in range(5)]
OPTIONS = (
    # name, edid, group, ARMA ids, DR, ER, RR, weight, value, effects, extra (enchantments, keywords, actor values), description, recipe, perks
    ("Armored", "Stealth", 1, FACTORY_ARMA, 71, 71, 60, 18.0, 300, ("bolstering", "troubleshooter"), ([], [], []),
     "The Assaultron's factory plating, bound in: close-fitting plates. More resistance the lower your health, and 15% less damage from robots.", ACTU_COMPONENTS, (("A", 1), ("S", 1))),
    ("Actuated", "Actuated", 2, [ACTU_ARMA + k for k in range(5)], 120, 120, 75, 20.0, 400, ("sprinter", "fortifying"), ([], [], []),
     "The lightest construction frame: a back pack, shoulder pads and leg panels. Faster, and +1 Strength and Endurance.", FACTORY_COMPS, (("A", 2), ("R", 2))),
    ("Hydraulic", "Hydraulic", 3, [HYDRA_ARMA + k for k in range(5)], 200, 200, 75, 28.0, 550, (), ([ENCH_JUMP, ENCH_FALL], [], [(STRENGTH, 2.0), (ENDURANCE, 2.0), (FALLING_DAMAGE_MOD, 100.0)]),
     "Pistons, hoses and motor discs: Strength and Endurance +2, no falling damage, higher jumps.", ((C_STEEL, 56), (C_RUBBER, 56), (C_CERAMIC, 56), (C_ADHESIVE, 28)), (("A", 4), ("R", 2))),
    ("Voltaic", "Voltaic", 4, [VOLT_ARMA + k for k in range(5)], 155, 195, 90, 28.0, 550, ("energy", "emp", "powered", "sharp", "vats",), ([], [], []),
     "Coils, discs and a big back unit. Faster action points, +1 Charisma and Intelligence, cheaper VATS.", VOLT_COMPS, (("A", 3), ("S", 3))),
    ("Invader", "Invader", 1, FACTORY_ARMA, 100, 100, 75, 18.0, 400, ("chameleon", "cunning", "cloaking"), ([], [], []),
     "The factory plating with a stealth field: harder to see while sneaking, +1 Agility and Perception, and a chance to vanish when hit in melee.", FACTORY_COMPS, (("A", 2), ("S", 2))),
    ("Infiltrator", "Infiltrator", 1, FACTORY_ARMA, 145, 145, 75, 18.0, 550, ("stealth", "powered", "sprinter", "cunning"), ([], [], []),
     "The factory plating with the best field: a stealth field (50% Chameleon while sneaking, drains action points as you move), faster action points and movement, +1 Agility and Perception.", VOLT_COMPS, (("A", 4), ("S", 3))),
    ("Grim", "Grim", 10, rough_arma(0x030008C0), 54, 54, 60, 32.0, 300, ("poison", "hunter",), ([], [], []),
     "Short shoulder caps, a narrow back plate and heavy shin plating: scrap plating (+14 lb of frame). 15% less damage from animals.", ((C_STEEL, 22), (C_SCREWS, 10), (C_COPPER, 16), (C_RUBBER, 2)), (("A", 1), ("B", 1))),
    ("Merciless", "Merciless", 5, rough_arma(0x03000890), 100, 100, 60, 39.0, 400, ("bleed", "radiation", "fortifying", "titan",), ([], [], []),
     "Ribbed plating and a boxy tank on the back (+21 lb of frame). +1 Strength and Endurance.", ((C_STEEL, 26), (C_SCREWS, 13), (C_COPPER, 14), (C_ADHESIVE, 18)), (("A", 3), ("B", 2))),
    ("Devil", "Devil", 6, rough_arma(0x030008B0), 63, 63, 60, 39.0, 400, ("bleed", "poison", "assassin", "cunning",), ([], [], []),
     "A scrap raider's patchwork (+21 lb of frame). 15% less damage from humans.", ((C_STEEL, 20), (C_SCREWS, 9), (C_COPPER, 17), (C_RUBBER, 4)), (("A", 2), ("B", 2))),
    ("Gorgon", "Gorgon", 7, rough_arma(0x030008D0), 80, 80, 75, 39.0, 400, ("bleed", "punishing", "freeze",), ([], [], []),
     "A serrated front, a wide spiked fan on the back, heavy arms and legs (+21 lb of frame). Reflects melee damage, and melee attackers may be frozen.", ((C_STEEL, 14), (C_SCREWS, 11), (C_COPPER, 14), (C_ADHESIVE, 16), (C_RUBBER, 4), (C_ALUMINUM, 10)), (("A", 3), ("B", 1))),
    ("Fury", "Fury", 8, rough_arma(0x030008E0), 150, 150, 75, 53.0, 550, ("bleed", "radiation", "poison", "powered", "sprinter",), ([], [], []),
     "Gorgon legs, Merciless arms, a close spiked front and the fan back pulled in (+35 lb of frame). Faster, +1 Strength and Endurance.", ((C_STEEL, 12), (C_SCREWS, 12), (C_COPPER, 14), (C_ADHESIVE, 20), (C_RUBBER, 2), (C_ALUMINUM, 15)), (("A", 3), ("B", 3))),
    ("Warmonger", "Warmonger", 9, rough_arma(0x03000880), 170, 170, 90, 53.0, 550, ("bleed", "radiation", "punishing", "duelist", "burn",), ([], [], []),
     "Spikes, a wide back drum and long wrapped legs (+35 lb of frame). Reflects melee damage, may disarm and burn attackers.", ((C_STEEL, 2), (C_SCREWS, 13), (C_COPPER, 14), (C_ALUMINUM, 30), (C_ADHESIVE, 24)), (("A", 4), ("B", 3))),
)
ARMOR_OPTIONS = OPTIONS
DROPPED = {"Gorgon"}          # owner, 2026-12-04: too close to the Fury. Its slot (ids) stays reserved; Fury uses its legs and the models stay
# The workbench description (owner, 2026-12-04): what the option does first, the look in a few words last.
DESCRIPTIONS = {
    "Stealth": "Bolstering: more resistance the lower your health. Troubleshooter's: 15% less damage from robots. The factory plating.",
    "Actuated": "Sprinter's: faster movement. Fortifying: +1 Strength and Endurance. Lean plating with a back pack.",
    "Hydraulic": "+2 Strength and Endurance, higher jumps, no falling damage. Pistons and hoses.",
    "Voltaic": "Every hit adds 10% energy damage. An EMP field shocks everything nearby. Powered: faster action points. Sharp: +1 Charisma and Intelligence. Cheaper VATS. Coils and a glowing back unit.",
    "Invader": "Chameleon: harder to see sneaking and standing still. Cunning: +1 Agility and Perception. Cloaking: may turn invisible when hit in melee. The factory plating.",
    "Infiltrator": "Stealth field: 50% Chameleon while sneaking (drains 2 action points while moving). Powered, Sprinter's, Cunning. The factory plating.",
    "Grim": "Melee hits poison the target. Hunter's: 15% less damage from animals. Scrap plating. +14 lb.",
    "Merciless": "Melee hits make targets bleed and irradiate them. Fortifying: +1 Strength and Endurance. Titan's: 15% less damage standing still. Ribbed plating, boxy back. +21 lb.",
    "Devil": "Melee hits make targets bleed and poison them. Assassin's: 15% less damage from humans. Cunning: +1 Agility and Perception. Scrap patchwork. +21 lb.",
    "Fury": "Melee hits make targets bleed, irradiate and poison them. Sprinter's: faster. Powered: faster action points. Spiked plating. +35 lb.",
    "Warmonger": "Melee hits make targets bleed and irradiate them. Punishing: reflects melee damage. Duelist's: may disarm attackers. May set attackers on fire. Spiked plating, wide back. +35 lb.",
}
# vanilla legendary armor mods whose effect properties (enchantments, effect keywords, actor values) the options copy: key -> (plugin, mod EDID)
EFFECTS = {"bolstering": ("Fallout4.esm", "mod_Legendary_Armor_ResistancesInverseHealth"), "sprinter": ("Fallout4.esm", "mod_Legendary_Armor_Speed"),
           "fortifying": ("Fallout4.esm", "mod_Legendary_Armor_Strength_and_Endurance"), "cunning": ("Fallout4.esm", "mod_Legendary_Armor_Agility_and_Perception"),
           "sharp": ("Fallout4.esm", "mod_Legendary_Armor_Charisma_and_Intelligence"), "powered": ("Fallout4.esm", "mod_Legendary_Armor_APRegen"),
           "vats": ("Fallout4.esm", "mod_Legendary_Armor_APCost"), "chameleon": ("Fallout4.esm", "mod_Legendary_Armor_Chameleon"),
           "duelist": ("Fallout4.esm", "mod_Legendary_Armor_Disarm"), "troubleshooter": ("Fallout4.esm", "mod_Legendary_Armor_LessDMGRobots"),
           "hunter": ("Fallout4.esm", "mod_Legendary_Armor_LessDMGAnimals"), "assassin": ("Fallout4.esm", "mod_Legendary_Armor_LessDMGHumans"),
           "freeze": ("DLCCoast.esm", "dlc03_mod_Legendary_Armor_ChanceToFreezeMeleeAttacker"), "punishing": ("Fallout4.esm", "mod_Legendary_Armor_ReflectDamage"),
           "titan": ("Fallout4.esm", "mod_Legendary_Armor_LessDamageStandStill"), "cloaking": ("DLCCoast.esm", "dlc03_mod_Legendary_Armor_GettingMeleedTriggersInvisibility"), "burn": ("DLCCoast.esm", "dlc03_mod_Legendary_Armor_ChanceToBurnMeleeAttacker")}
GENERIC_LEGENDARY_KEYWORDS = {0x001CC46A, 0x001B3FAC}       # the "is legendary" markers every legendary mod sets: not copied (our options are not legendary items)
COAST_PATH = Path.home() / ".local/share/Steam/steamapps/common/Fallout 4/Data/DLCCoast.esm"


def vanilla_effects():
    """key -> the effect properties (24 bytes each) of the vanilla legendary mod: the enchantments, effect keywords and actor values only."""
    want = {mod: key for key, (_, mod) in EFFECTS.items()}
    out = {}
    for path in (GAME, COAST_PATH):
        for sig, fid, subs in records(str(path), {"OMOD"}):
            e = edid(subs) or ""
            if e in want:
                data = dict(subs)["DATA"]
                n = struct.unpack_from("<I", data, 4)[0]
                props = data[len(data) - 24 * n:]
                keep = []
                for i in range(n):
                    pr = props[24 * i:24 * i + 24]
                    _, _, idx, a, _ = struct.unpack_from("<IIIII", pr)
                    if idx == 0 or idx == 10 or (idx == 3 and a not in GENERIC_LEGENDARY_KEYWORDS):
                        keep.append(pr)
                out[want[e]] = keep
    missing = set(EFFECTS) - set(out)
    if missing:
        raise SystemExit("FAIL: vanilla legendary mods not found: %s" % sorted(missing))
    return out


def perk_condition(perk):
    """HasPerk (the player has it), as the robot recipes."""
    c = bytes.fromhex("000000000000803fc0010000") + struct.pack("<I", perk) + bytes.fromhex("0000000002000000" + "14000000ffffffff")
    assert len(c) == 32
    return c


# the five lining slots: (slot name, edid part, attach point, which vanilla metal armor linings fit it)
LINING_SLOTS = (("Chest", "Chest", AP_CHEST, ("Torso_",)), ("Left Arm", "LArm", AP_LARM, ("LimbArm_", "Limb_")), ("Right Arm", "RArm", AP_RARM, ("LimbArm_", "Limb_")),
                ("Left Leg", "LLeg", AP_LLEG, ("LimbLeg_", "Limb_")), ("Right Leg", "RLeg", AP_RLEG, ("LimbLeg_", "Limb_")))
LINING_EXCLUDE = {"LimbLeg_ReducedFallingDamage"}       # the Hydraulic option already carries a falling damage effect: no overlap between the armor option and the linings


def load_strings():
    """Vanilla's text: id -> string, from the extracted Fallout4_en .strings (names) and .dlstrings (descriptions)."""
    base = ASSAULT_BUILD / "extracted/strings"

    def read(path, lengthed):
        d = path.read_bytes()
        n = struct.unpack_from("<I", d, 0)[0]
        start, out = 8 + 8 * n, {}
        for i in range(n):
            sid, off = struct.unpack_from("<II", d, 8 + 8 * i)
            if lengthed:
                ln = struct.unpack_from("<I", d, start + off)[0]
                out[sid] = d[start + off + 4:start + off + 4 + ln].rstrip(b"\0").decode("utf8", "replace")
            else:
                out[sid] = d[start + off:d.index(b"\0", start + off)].decode("utf8", "replace")
        return out
    try:
        return read(base / "fallout4_en.strings", False), read(base / "fallout4_en.dlstrings", True)
    except OSError as e:
        raise SystemExit("FAIL: vanilla strings not extracted (%s): extract strings/fallout4_en from Fallout4 - Interface.ba2 into %s" % (e, base))


def vanilla_metal_linings():
    """Vanilla's metal armor lining mods, read from the game: key (e.g. 'Torso_Explosion2') -> property count and bytes, name, description and recipe parts."""
    full, desc = load_strings()
    prefix = "mod_armor_Metal_Lining_"
    omods, cobjs = {}, {}
    for sig, fid, subs in records(str(GAME), {"OMOD", "COBJ"}):
        d = dict(subs)
        if sig == "OMOD":
            e = edid(subs) or ""
            if e.startswith(prefix) and not e[len(prefix):].startswith("modcol") and "LNAM" in d:
                omods[fid] = (e[len(prefix):], subs)
        elif len(d.get("CNAM", b"")) == 4:
            cobjs[struct.unpack("<I", d["CNAM"])[0]] = subs
    out = {}
    for fid, (key, subs) in omods.items():
        d = dict(subs)
        data = d["DATA"]
        count = struct.unpack_from("<I", data, 4)[0]
        recipe = [(k, v) for k, v in cobjs[fid] if k in ("FVPA", "CTDA", "INTV")] if fid in cobjs else []
        out[key] = {"count": count, "props": data[len(data) - 24 * count:], "name": full[struct.unpack("<I", d["FULL"])[0]], "desc": desc.get(struct.unpack("<I", d["DESC"])[0], ""), "recipe": recipe}
    return out


def omod_data(attach, props):
    return struct.pack("<II", 0, len(props)) + bytes(2) + b"ARMO" + bytes(2) + struct.pack("<III", attach, 0, 0) + b"".join(props)


def p_int(index, func, value):
    return struct.pack("<III", 0, func, index) + struct.pack("<II", value, 0) + bytes(4)


def p_float(index, func, value):
    return struct.pack("<III", 1, func, index) + struct.pack("<fI", value, 0) + bytes(4)


def p_form(index, formid):
    return struct.pack("<III", 4, 2, index) + struct.pack("<II", formid, 0x1B8) + bytes(4)


def p_pair(index, formid, value):
    return struct.pack("<III", 6, 2, index) + struct.pack("<If", formid, value) + bytes(4)


def loose_mod(formid, edid_, name):
    """The inventory item a removed mod becomes (a vanilla 'loose mod'), and installing from it costs nothing."""
    return record("MISC", formid, b"".join([
        text("EDID", "miscmod_" + edid_), sub("OBND", LOOSE_OBND), sub("PTRN", struct.pack("<I", LOOSE_PTRN)), text("FULL", name),
        text("MODL", LOOSE_MODEL), sub("MODT", LOOSE_MODT), sub("KSIZ", struct.pack("<I", 1)), sub("KWDA", struct.pack("<I", LOOSE_KEYWORD)),
        sub("DATA", struct.pack("<if", 20, 0.5))]))


# ---- Our own on-hit effects (owner, 2026-12-04), the PAX method: a constant enchantment on the option adds a hidden perk; the perk applies a spell on a hit (perk entry 51, "apply combat
# hit spell"), the spell holding the effect entries of a vanilla weapon enchantment unchanged. No script. Bleed, poison and radiation apply on melee hits (a 1H, 2H or unarmed weapon).
# Energy damage reuses the robot's own perk: an actor value (DLC01Bot_EnergyDamage_AV, set to 10 by the option) times 0.01 of each hit, for every attack. The Overboss field is vanilla's
# EMP field enchantment (level 4: energy damage to everything near), the same effect Nuka-World's Overboss torso carries.
OWN_BASE = 0x03000D00
HIT_SPELL = 0x0014615A                                  # SpellPA_RustyKnuckles: the delivery spell whose type and cast data the hit spells copy
ADD_PERK_EFFECT, ADD_PERK_ENCH, VANILLA_PERK = 0x001F4423, 0x001F4425, 0x001F4166
KW_UNARMED, KW_MELEE_1H, KW_MELEE_2H = 0x0005240E, 0x0004A0A4, 0x0004A0A5
HAS_KEYWORD = 560                                        # condition function
ROBOT_ENERGY_PERK, ROBOT_ENERGY_AV = 0x02001291, 0x02001292       # DLCRobot.esm's own: the perk (entry reads the actor value) and the value
ENERGY_AV_AMOUNT = 10.0                                  # the perk reads 1% of each hit per point: 10 is +10% (owner)
STEALTH_ENCH = 0x03000D28                            # the Infiltrator's stealth enchantment
# The test logger (Assault:RiderLog, papyrus/Assault): a script effect on every Armor option that reports what is worn and which riders land (owner, 2026-12-04). Build with ASSAULT_TEST_LOG=0 to leave it out.
TEST_LOG = os.environ.get("ASSAULT_TEST_LOG", "1") != "0"
MARKER_BASE, LOG_EFFECT, LOG_ENCH = 0x03000D40, 0x03000D60, 0x03000D61          # one marker keyword per option (the logger names the worn option from it); the logger's effect and enchantment
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716                                # PA_MedicPumpEffect, EnchPA_MedicPump: the script-effect data a script effect copies
EMP_FIELD_ENCH = 0x000BA46C                              # mod_Lining_FieldGen_EMP_CloakEnchantment_4
# key -> (name, description, vanilla weapon enchantment whose effect entries the hit spell copies)
HIT_EFFECTS = (("bleed", "Serrated", "Melee hits make the target bleed.", 0x0009733E),
               ("poison", "Noxious", "Melee hits poison the target.", 0x00085700),
               ("radiation", "Toxic", "Melee hits irradiate the target.", 0x00063E9F))
OWN_ENCH = {}                                            # key -> our enchantment id, filled by own_effect_records()


def melee_conditions():
    """Weapon is one-handed, two-handed or unarmed: three keyword checks joined by OR (type bit 0)."""
    def cond(kw, or_):
        return sub("CTDA", struct.pack("<B3xfH2xIIIIi", 1 if or_ else 0, 1.0, HAS_KEYWORD, kw, 0, 0, 0, -1))
    return cond(KW_UNARMED, True) + cond(KW_MELEE_1H, True) + cond(KW_MELEE_2H, False)


def own_effect_records():
    """(spells, perks, mgefs, enchs): one chain per hit effect, and one add-perk chain for the energy damage. Reads vanilla for the copied parts."""
    wanted = {HIT_SPELL, ADD_PERK_EFFECT, ADD_PERK_ENCH, MEDIC_EFFECT, MEDIC_ENCH} | {e for *_, e in HIT_EFFECTS}
    vanilla = {fid: dict(subs) | {"_all": subs} for sig, fid, subs in records(str(GAME), {"MGEF", "ENCH", "SPEL"}) if fid in wanted}
    if set(vanilla) != wanted:
        raise SystemExit("FAIL: vanilla records for the on-hit effects not found: %s" % sorted(hex(x) for x in wanted - set(vanilla)))
    hit = vanilla[HIT_SPELL]
    add_effect, add_ench = vanilla[ADD_PERK_EFFECT], vanilla[ADD_PERK_ENCH]
    if add_effect["DATA"].count(struct.pack("<I", VANILLA_PERK)) != 1:
        raise SystemExit("FAIL: the vanilla add-perk effect is not as expected")
    spells, perks, mgefs, enchs = [], [], [], []

    def add_perk_chain(base, edid_, name, perk_id):
        mgefs.append(record("MGEF", base + 2, b"".join([
            text("EDID", edid_ + "AddPerk"), text("FULL", name), sub("DATA", add_effect["DATA"].replace(struct.pack("<I", VANILLA_PERK), struct.pack("<I", perk_id))),
            sub("SNDD", b""), sub("DNAM", bytes(4))])))
        enchs.append(record("ENCH", base + 3, b"".join([
            text("EDID", edid_ + "Ench"), sub("OBND", bytes(12)), text("FULL", name), sub("ENIT", add_ench["ENIT"]),
            sub("EFID", struct.pack("<I", base + 2)), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))])))
    for i, (key, name, desc, vanilla_ench) in enumerate(HIT_EFFECTS):
        base = OWN_BASE + 8 * i
        entries = [sub(t, d) for t, d in vanilla[vanilla_ench]["_all"] if t in ("EFID", "EFIT", "CTDA")]
        spells.append(record("SPEL", base, b"".join([
            text("EDID", "AssaultHit_" + key), sub("OBND", bytes(12)), text("FULL", name), sub("ETYP", hit["ETYP"]), text("DESC", ""), sub("SPIT", hit["SPIT"])] + entries)))
        perks.append(record("PERK", base + 1, b"".join([
            text("EDID", "AssaultPerk_" + key), text("FULL", name), text("DESC", desc), sub("DATA", bytes((0, 0, 1, 0, 1))),
            sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((51, 10, 3))), sub("PRKC", bytes((1,))), melee_conditions(),
            sub("EPFT", b"\x05"), sub("EPFB", bytes(2)), sub("EPFD", struct.pack("<I", base)), sub("PRKF", b"")])))
        add_perk_chain(base, "AssaultHit_" + key, name, base + 1)
        OWN_ENCH[key] = base + 3
    base = OWN_BASE + 8 * len(HIT_EFFECTS)
    add_perk_chain(base, "AssaultEnergy", "Voltaic Charge", ROBOT_ENERGY_PERK)
    OWN_ENCH["energy"] = base + 3
    OWN_ENCH["emp"] = EMP_FIELD_ENCH
    # The Chinese stealth suit's stealth, as a constant enchantment (the suit applies a spell with a script; its two effects are vanilla records): Chameleon 50 while sneaking and the player's
    # action points are above 1 (moving or still), and a 2 point action point drain only while sneaking and moving. Conditions: 14 GetValue (action points 0x2D5), 286 IsSneaking, 25 IsMoving.
    def cond(func, param, op=0x00):
        return sub("CTDA", struct.pack("<B3xfH2xIIIIi", op, 1.0, func, param, 0, 0, 0, -1))
    enchs.append(record("ENCH", STEALTH_ENCH, b"".join([
        text("EDID", "AssaultInfiltratorField"), sub("OBND", bytes(12)), text("FULL", "Infiltrator Field"), sub("ENIT", add_ench["ENIT"]),
        sub("EFID", struct.pack("<I", 0x000976E0)), sub("EFIT", struct.pack("<fII", 50.0, 0, 0)), cond(14, 0x2D5, 0x40), cond(286, 0),
        sub("EFID", struct.pack("<I", 0x0003E060)), sub("EFIT", struct.pack("<fII", 2.0, 0, 0)), cond(25, 0), cond(286, 0)])))
    OWN_ENCH["stealth"] = STEALTH_ENCH
    if TEST_LOG:
        medic, medic_ench = vanilla[MEDIC_EFFECT], vanilla[MEDIC_ENCH]
        if not medic["VMAD"].startswith(struct.pack("<hhH", 6, 2, 1)):
            raise SystemExit("FAIL: the Medic Pump's script attachment is not laid out as expected")
        name = "Assault:RiderLog"
        mgefs.append(record("MGEF", LOG_EFFECT, b"".join([
            text("EDID", "AssaultRiderLogEffect"), sub("VMAD", struct.pack("<hhHH", 6, 2, 1, len(name)) + name.encode() + struct.pack("<BH", 0, 0)), text("FULL", "Rider Log"),
            sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))])))
        enchs.append(record("ENCH", LOG_ENCH, b"".join([
            text("EDID", "AssaultRiderLogEnch"), sub("OBND", bytes(12)), text("FULL", "Rider Log"), sub("ENIT", medic_ench["ENIT"]),
            sub("EFID", struct.pack("<I", LOG_EFFECT)), sub("EFIT", medic_ench["EFIT"])])))
    return spells, perks, mgefs, enchs


def modular_records():
    """(keywords, armo, omods, cobjs, miscs) of the modular frame."""
    keywords = [keyword(MARKER_BASE + i, "Assault_Option_" + o[1], 0) for i, o in enumerate(OPTIONS)] + [keyword(AP_ARMOR, "ap_Assault_Armor", 2, "Armor")] + [keyword(ap, "ap_Assault_" + e, 2, n + " Lining") for n, e, ap, _ in LINING_SLOTS] + [keyword(MA_FRAME, "ma_Assault_Frame", 5)]
    # the ARMO: addon group 0 is the bare frame (the body and the gloves); every armor option is its own group that repeats them
    body, gloves = UNARM_ARMA, WETSUIT_ADDONS[1]
    groups = [(0, [])] + sorted({o[2]: (o[2], o[3]) for o in OPTIONS}.values())
    models = b"".join(sub("INDX", struct.pack("<H", g)) + sub("MODL", struct.pack("<I", a)) for g, extra in groups for a in [body, gloves] + extra)
    value, weight, rating, rad = MODF_STATS
    mask = wetsuit_slots()
    for slot in (41, 42, 43, 44, 45):
        mask |= 1 << (slot - 30)
    kws = (OBJECT_TYPE_ARMOR, MA_PAINT, MA_FRAME)
    aps = (AP_PAINT, AP_ARMOR) + tuple(ap for _, _, ap, _ in LINING_SLOTS)
    armo = record("ARMO", MODF_ARMO, b"".join([
        text("EDID", "AssaultFrameModular"), sub("OBND", BOUNDS), sub("PTRN", struct.pack("<I", PREVIEW)), text("FULL", "Assault Frame"),
        text("MOD2", FRAME_GROUND), sub("BOD2", struct.pack("<I", mask)), sub("RNAM", struct.pack("<I", HUMAN)),
        sub("KSIZ", struct.pack("<I", len(kws))), sub("KWDA", struct.pack("<%dI" % len(kws), *kws)),
        text("DESC", MODF_DESCRIPTION), models,
        sub("DATA", struct.pack("<ifi", value, weight, 0)), sub("FNAM", struct.pack("<HHI", rating, 0, 0)),
        sub("DAMA", struct.pack("<IIIIII", ENERGY, rating, RADIATION, rad, POISON_DT, POISON_RESIST)),
        sub("APPR", struct.pack("<%dI" % len(aps), *aps))]))
    omods, cobjs, miscs = [], [], []
    effects = vanilla_effects()
    for i, (name, edid_, group, addons, dr, er, rr, wt, val, fx, (enchs, kwl, avs), desc, comps, perks) in enumerate(OPTIONS):
        if name in DROPPED:
            continue
        desc = DESCRIPTIONS.get(edid_, desc)
        props = [p_int(7, 0, group), p_int(6, 2, dr - FRAME_BASE[0]), p_float(4, 2, wt), p_int(5, 2, val),
                 p_pair(9, ENERGY, float(er - FRAME_BASE[1])), p_pair(9, RADIATION, float(rr - FRAME_BASE[2]))]
        props += [p_form(0, e) for e in enchs] + [p_form(3, k) for k in kwl] + [p_pair(10, av, amount) for av, amount in avs]
        props.append(p_form(3, MARKER_BASE + i))
        if TEST_LOG:
            props.append(p_form(0, LOG_ENCH))
        for key in fx:
            if key in OWN_ENCH:
                props.append(p_form(0, OWN_ENCH[key]))
                if key == "energy":
                    props.append(p_pair(10, ROBOT_ENERGY_AV, ENERGY_AV_AMOUNT))
            else:
                props += effects[key]
        omods.append(record("OMOD", OMOD_ARMOR + i, b"".join([
            text("EDID", "AssaultArmor_" + edid_), text("FULL", name), text("DESC", desc), sub("DATA", omod_data(AP_ARMOR, props)),
            sub("MNAM", struct.pack("<I", MA_FRAME)), sub("LNAM", struct.pack("<I", MISC_ARMOR + i))])))
        miscs.append(loose_mod(MISC_ARMOR + i, "AssaultArmor_" + edid_, "Frame Armor: " + name))
        cobjs.append(record("COBJ", COBJ_MOD + i, b"".join([
            text("EDID", "co_AssaultMod_Armor_" + edid_), sub("FVPA", b"".join(struct.pack("<II", c, n) for c, n in comps))]
            + [sub("CTDA", perk_condition(PERK[pk])) for pk in perks]
            + [sub("CNAM", struct.pack("<I", OMOD_ARMOR + i)), sub("INTV", struct.pack("<HH", 1, 0))])))
    vanilla = vanilla_metal_linings()
    j = 0
    for slot_name, slot_edid, ap, prefixes in LINING_SLOTS:
        for key in sorted(vanilla):
            if not key.startswith(prefixes) or key in LINING_EXCLUDE:
                continue
            v = vanilla[key]
            ename = "AssaultLining_%s_%s" % (slot_edid, key)
            data = struct.pack("<II", 0, v["count"]) + bytes(2) + b"ARMO" + bytes(2) + struct.pack("<III", ap, 0, 0) + v["props"]
            omods.append(record("OMOD", OMOD_LINING + j, b"".join([
                text("EDID", ename), text("FULL", v["name"]), text("DESC", v["desc"]), sub("DATA", data),
                sub("MNAM", struct.pack("<I", MA_FRAME)), sub("LNAM", struct.pack("<I", MISC_LINING + j))])))
            miscs.append(loose_mod(MISC_LINING + j, ename, "%s (%s)" % (v["name"], slot_name)))
            cobjs.append(record("COBJ", COBJ_LINING + j, b"".join(
                [text("EDID", "co_AssaultMod_Lining_%s_%s" % (slot_edid, key))] + [sub(k, val) for k, val in v["recipe"] if k == "FVPA"]
                + [sub("DESC", bytes(4))] + [sub(k, val) for k, val in v["recipe"] if k == "CTDA"]
                + [sub("CNAM", struct.pack("<I", OMOD_LINING + j))] + [sub(k, val) for k, val in v["recipe"] if k == "INTV"])))
            j += 1
    print("modular frame: %d armor options, %d lining options in %d slots, %d loose mods, ARMO %08X, %d model entries" % (
        len(OPTIONS), j, len(LINING_SLOTS), len(miscs), MODF_ARMO, sum(len(e) + 2 for _, e in groups)))
    if OMOD_LINING + j > 0x03000B00 or MISC_LINING + j > 0x03000C00 or COBJ_LINING + j > 0x03001000:
        raise SystemExit("FAIL: more lining options than the id blocks hold")
    return keywords, armo, omods, cobjs, miscs

def build():
    """The plugin (owner, 2026-12-03, cleaned up): two frames on the Assaultron's own body, Assault Frame - Stealth (the plates bound in) and Assault Frame - Hydraulic,
    with paint on both and the Hydraulic's built-in systems. Everything from the earlier experiments (the old human-body Hydraulic suit and its pieces, the stealth
    legs, the plates as items, the A/B and arm-turn tests) is gone; the model addons of the plates are kept because the Stealth suit wears them."""
    base = vanilla()
    plate_st = [piece_stats(slot, ve, bonus, base[ve]) for slot, _, _, ve, bonus in PLATES]
    suit_stats = (150 + sum(s["value"] for s in plate_st), 6.0 + sum(s["weight"] for s in plate_st), 10 + sum(s["rating"] for s in plate_st), 5 + sum(s["rad"] for s in plate_st))
    print("Assault Frame - Stealth (bound): value %d, weight %.1f, resist %d, radiation %d" % suit_stats)
    ch_arma, ch_armo = chassis_records(plates=True, stats=suit_stats, desc=SUIT_BOUND_DESCRIPTION)
    armas, armos = [ch_arma], [ch_armo]
    hy_arma, hy_armo = hydra_records()
    armas += hy_arma
    armos.append(hy_armo)
    ac_arma, ac_armo = actuated_records()
    armas += ac_arma
    armos.append(ac_armo)
    vo_arma, vo_armo = voltaic_records()
    armas += vo_arma
    armos.append(vo_armo)
    un_arma, un_armo = unarmored_records()
    armas.append(un_arma)
    armos.append(un_armo)
    ro_arma, ro_armos = rough_records()
    armas += ro_arma
    armos += ro_armos
    pl_arma, _ = plate_records(base, NON_PLAYABLE)             # only the addons are used: the plates are bound into the Stealth suit
    armas += pl_arma
    p_kws, p_omods, p_cobjs = paint_records()
    o_spells, o_perks, o_mgefs, o_enchs = own_effect_records()
    m_kws, m_armo, m_omods, m_cobjs, m_miscs = modular_records()
    armos.append(m_armo)
    groups = [("KYWD", [keyword_ap()] + p_kws + m_kws), ("MGEF", [mgef_jump()] + o_mgefs),
              ("ENCH", [ench(ENCH_JUMP, "AssaultHydraulicJump", "Hydraulic Jump Assist", MGEF_JUMP, JUMP_MAGNITUDE),
                        ench(ENCH_FALL, "AssaultHydraulicFall", "Hydraulic Shock Absorbers", MGEF_FALLING, 100.0)] + o_enchs),
              ("SPEL", o_spells), ("PERK", o_perks),
              ("ARMO", armos), ("ARMA", armas), ("OMOD", [omod_systems()] + p_omods + m_omods), ("MISC", m_miscs), ("COBJ", [recipe(), recipe_actuated()] + p_cobjs + m_cobjs)]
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

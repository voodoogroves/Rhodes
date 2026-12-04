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
    ro_arma, ro_armos = rough_records()
    armas += ro_arma
    armos += ro_armos
    pl_arma, _ = plate_records(base, NON_PLAYABLE)             # only the addons are used: the plates are bound into the Stealth suit
    armas += pl_arma
    p_kws, p_omods, p_cobjs = paint_records()
    groups = [("KYWD", [keyword_ap()] + p_kws), ("MGEF", [mgef_jump()]),
              ("ENCH", [ench(ENCH_JUMP, "AssaultHydraulicJump", "Hydraulic Jump Assist", MGEF_JUMP, JUMP_MAGNITUDE),
                        ench(ENCH_FALL, "AssaultHydraulicFall", "Hydraulic Shock Absorbers", MGEF_FALLING, 100.0)]),
              ("ARMO", armos), ("ARMA", armas), ("OMOD", [omod_systems()] + p_omods), ("COBJ", [recipe(), recipe_actuated()] + p_cobjs)]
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

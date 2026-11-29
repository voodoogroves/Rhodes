#!/usr/bin/env python3
"""Build the PAX attachment test plugin: wearables that should show on power armor.

A and B are plain apparel; in game the suit refuses them ("you can not equip that in power
armor"). C and D are the same models marked as power armor pieces (ArmorTypePower, with
health). E is the shield itself (PA piece, slot 56): its model is not in the zip; build it with
scripts/nif/placeshield.py --mounts --write and put it at Meshes\\PAX\\Test\\ShieldE.nif in the mod.

    python3 -B build_test1.py [OUT.zip]        default ~/Downloads/PAX-Test1.zip

Round 2, proofs of concept with no scripts:
  F "PAX Shield (proof)": E with armor rating 50, energy 30 and -1 Agility while worn
  Perk PAXSprintProof: sprinting costs no AP while in power armor
  Perk PAXLockProof: in power armor, a locked object offers "PAX: Force Lock" (does nothing)
  Chemistry station recipe: F from a Super Mutant Heavy Gauntlet and one steel

Round 3, ritual claw gauntlet (right arm, slot 53), no scripts:
  "PAX Claw In / Out / Angled": two ritual blades rolled three ways. Build each model with
      scripts/nif/writeclaw.py MESHES ClawRitual<In|Out|Angled>.nif --roll <-90|90|45>
  "PAX Claw Officer" and "PAX Claw Assaultron" (electrified, looks only so far):
      scripts/nif/writeclaw.py MESHES ClawOfficer.nif --claw officer
      scripts/nif/writeclaw.py MESHES ClawAssaultron.nif --claw assaultron_shock
    Put the models at Meshes\\PAX\\Test\\ in the mod.
  While one is worn, a perk doubles unarmed and bash damage (an obvious value, for testing).
  Chemistry station recipe: Claw In from a machete and one steel, gated on the perk
  PAXClawResearch (add it by console; the real research and SPECIAL cost need a script).

Round 4, Raider right arm swap spike, no scripts and no new models:
  Two arm model mods of our own on the vanilla arm model attach point, offered only on items with
  ma_PA_Raider_RArm (the plain Raider right arm and the Overboss one carry it):
  "PAX Spike Arm (T-60 look)" points at the vanilla T-60 right arm so a swap is obvious, and
  "PAX Raider Arm" points back at the vanilla Raider model. Each has a one-steel recipe. The
  question is whether the power armor station offers the slot and what the swap keeps.

Round 5, crafted power armor piece spike, no scripts:
  "Scrappy Raider Left Leg": a new armor piece copied from the vanilla Raider left leg, crafted with
  Welded Plate already on it. Its own values are health 200, armor 50 and energy resistance 25,
  so it comes out at 250 / 70 / 25 (Raider II protection, two and a half times its health: the set
  is for durability, not protection; the arms are the same). The recipe
  charges the vanilla welding components, steel and a teddy bear. It has its own copy of the power armor naming
  rules so it reads "Scrappy Raider" (English only, read from the game's string table at build time),
  and one combination that fits our own
  leg model mod. That mod points at our own model, the Raider left leg with junk merged in
  (scripts/nif/writeleg.py), put at Meshes\\PAX\\Armor\\ScrappyLeftLeg.nif in the mod.
  Chemistry station recipe.

  "Scrappy Raider Right Leg" is the same from the Raider right leg, its recipe asking for a cooking
  pot and a hubcap; its model goes at Meshes\\PAX\\Armor\\ScrappyRightLeg.nif.

  "Scrappy Raider Torso" likewise from the Raider torso (500 / 220 / 100 welded; six aluminum,
  eight steel, six plastic and a double-barrel shotgun); its model goes at Meshes\\PAX\\Armor\\ScrappyTorso.nif.

  "Scrappy Raider Bladed Right Arm" from the Raider right arm, with its own naming copy; its recipe
  asks for three aluminum, steel and the sacrificial blade from Kremvh's Tooth. Its model goes at
  Meshes\\PAX\\Armor\\ScrappyBladedArm.nif. While worn, punches carry the bleed and
  poison of Kremvh's Tooth (the vanilla enchantments' effects, applied by a hidden perk).

  "Scrappy Raider Brick Left Arm" from the Raider left arm, with its own naming copy; its recipe
  asks for three aluminum, steel and a Power Fist. Its model goes at
  Meshes\\PAX\\Armor\\ScrappyBrickArm.nif. While worn, punches do 25% more damage and
  the target's damage resistance counts 25% less.

  Each of these recipes also uses up the matching vanilla Raider piece, from the inventory or the
  workshop; the recipe's description warns about it.

  Backup recipes at the chemistry station make a teddy bear, a cooking pot or a hubcap from many
  more components than they scrap into.

  "Scrappy Raider Helmet" from the Raider helmet (health 200, armor 100, energy 50 as crafted;
  three aluminum and six steel); its model goes at Meshes\\PAX\\Armor\\ScrappyHelmet.nif.

  The volley's weapon: a copy of the double barrel firing one pellet of 5 damage, fired only by
  script, once from each of several points. (Its aim model, cone 24 degrees, seems to be ignored
  by script fire.)

  The Scrappy torso carries an enchantment whose effect runs the script PAX:TorsoVolley while worn.

  The arm recipes also take the junk behind their shoulder fences: an alarm clock and a baseball
  glove (bladed), a dog bowl and a lunchbox (brick).

Writes PAXTest1.esp (light; master Fallout4.esm) in a zip that MO2 can install. It holds only
records that point at base game models; the add-perk magic effect's data is copied from
Fallout4.esm at build time. The zip is build output: do not commit it.
"""
import struct
import sys
import zipfile
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "scripts/esp"))
import esp  # noqa: E402

GAME = Path.home() / ".local/share/Steam/steamapps/common/Fallout 4/Data/Fallout4.esm"

FORM_VERSION = 131
HUMAN_RACE, POWER_ARMOR_RACE = 0x00013746, 0x0001D31E
ARMOR_TYPE_POWER = 0x0004D8A1                       # keyword
REDUCE_AGILITY = 0x0004BAD7                         # magic effect abReduceAgility
GAUNTLET, STEEL = 0x00248FD3, 0x0001FABD            # SupermutantArmor0_Arms_Playable, c_Steel
CHEMLAB, RECIPE_UTILITY = 0x00102158, 0x0006980C    # workbench and category keywords
ENERGY = 0x00060A81                                 # damage type
GET_LOCKED, WORN_HAS_KEYWORD = 5, 682               # condition functions
OWN_ENCH, OWN_SPRINT, OWN_LOCK, OWN_RECIPE = 0x01000810, 0x01000811, 0x01000812, 0x01000813
GROUND = r"Actors\Supermutant\CharacterAssets\SMArmor0_ArmsGO.nif"
# The ground model's bounds and preview transform, as on the vanilla item 00248FD3 that uses it.
GROUND_BOUNDS = struct.pack("<6h", -23, -25, -1, 24, 25, 24)
GROUND_PREVIEW = 0x0022FD4B
MUTANT_ARMS = r"Actors\Supermutant\CharacterAssets\SMArmor0_Arms.nif"
X01_ARM = r"Actors\PowerArmor\CharacterAssets\Mods\PA_X1_LArm.nif"
SHIELD = r"PAX\Test\ShieldE.nif"
# The shield items' dropped and preview model: the vanilla one with only the plated gauntlet,
# made with scripts/nif/trimparts.py --keep 1 and put at Meshes\PAX\Test\ShieldGO.nif.
SHIELD_GROUND = r"PAX\Test\ShieldGO.nif"
SHIELD_BOUNDS = struct.pack("<6h", -13, -26, -2, 25, 25, 25)
ITEMS = [  # editor id, name, body slot, worn model, power armor piece; append only (form IDs)
    ("PAXTestA", "PAX Test A (mutant arms)", 56, MUTANT_ARMS, False),
    ("PAXTestB", "PAX Test B (X-01 left arm)", 57, X01_ARM, False),
    ("PAXTestC", "PAX Test C (mutant arms, PA piece)", 56, MUTANT_ARMS, True),
    ("PAXTestD", "PAX Test D (X-01 left arm, PA piece)", 57, X01_ARM, True),
    ("PAXTestE", "PAX Test E (left arm shield)", 56, SHIELD, True),
    ("PAXShieldProof", "PAX Shield (proof)", 56, SHIELD, True),
]
PROOF = "PAXShieldProof"                            # the item with protection and a drawback


def sub(tag, data):
    return tag.encode() + struct.pack("<H", len(data)) + data


def text(tag, value):
    return sub(tag, value.encode("ascii") + b"\0")


def u32(tag, value):
    return sub(tag, struct.pack("<I", value))


def record(tag, formid, body, flags=0):
    return tag.encode() + struct.pack("<IIIIHH", len(body), flags, formid, 0, FORM_VERSION, 0) + body


def group(tag, records):
    body = b"".join(records)
    return b"GRUP" + struct.pack("<I4sIII", len(body) + 24, tag.encode(), 0, 0, 0) + body


def condition(function, parameter):
    """True (== 1) for the object the condition runs on."""
    return sub("CTDA", struct.pack("<B3xfH2xIIIIi", 0, 1.0, function, parameter, 0, 0, 0, -1))


def perk(formid, edid, name, description, entry, function, tabs, value_type, value):
    """A hidden one-rank perk with one entry point. tabs: list of condition lists."""
    body = [text("EDID", edid), text("FULL", name), text("DESC", description),
            sub("DATA", bytes((0, 0, 1, 0, 1))), sub("PRKE", bytes((2, 0, 0))),
            sub("DATA", bytes((entry, function, len(tabs))))]
    for number, conditions in enumerate(tabs):
        if conditions:
            body += [sub("PRKC", bytes((number,)))] + conditions
    body += [sub("EPFT", bytes((value_type,))), sub("EPFB", bytes(2))] + value + [sub("PRKF", b"")]
    return record("PERK", formid, b"".join(body))


def extras():
    drawback = record("ENCH", OWN_ENCH, b"".join([
        text("EDID", "PAXShieldDrawback"), sub("OBND", bytes(12)), text("FULL", "Heavy Shield"),
        sub("ENIT", struct.pack("<9I", 0, 0, 0, 0, 0, 6, 0, 0, 0)),   # as EnchClothingAgility
        u32("EFID", REDUCE_AGILITY), sub("EFIT", struct.pack("<fII", 1.0, 0, 0))]))
    in_suit = [condition(WORN_HAS_KEYWORD, ARMOR_TYPE_POWER)]
    perks = [
        perk(OWN_SPRINT, "PAXSprintProof", "PAX Sprint Proof", "Sprinting costs no AP in power armor.",
             96, 3, [in_suit], 1, [sub("EPFD", struct.pack("<f", 0.0))]),
        perk(OWN_LOCK, "PAXLockProof", "PAX Lock Proof", "Prompt test.",
             14, 9, [in_suit, [condition(GET_LOCKED, 0)]], 4,
             [text("EPF2", "PAX: Force Lock"), sub("EPF3", bytes(2))])]
    shield = 0x01000800 + 2 * [i[0] for i in ITEMS].index(PROOF)
    recipe = record("COBJ", OWN_RECIPE, b"".join([
        text("EDID", "PAXShieldRecipe"), sub("FVPA", struct.pack("<4I", GAUNTLET, 1, STEEL, 1)),
        text("DESC", "A power armor shield cut from a super mutant gauntlet."),
        u32("CNAM", shield), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY),
        u32("INTV", 1)]))
    return drawback, perks, recipe


CLAW_SLOT = 53
CLAWS = [  # name, worn model, dropped model, its bounds; append only (form IDs from 0x820)
    ("In", "ClawRitualIn", None, None),
    ("Out", "ClawRitualOut", None, None),
    ("Angled", "ClawRitualAngled", None, None),
    ("Officer", "ClawOfficer", r"Weapons\ChineseOfficerSword\SerratedBladeShock.nif", (-2, -6, -1, 3, 55, 3)),
    ("Assaultron", "ClawAssaultron", r"DLC01\Weapons\AssaultronBlade\ElectroBlade.nif", (-3, 8, -1, 3, 54, 1)),
]
OWN_CLAW_EFFECT, OWN_CLAW_ENCH, OWN_CLAW_PERK = 0x01000830, 0x01000831, 0x01000832
OWN_RESEARCH, OWN_CLAW_RECIPE = 0x01000833, 0x01000834
UNARMED, MACHETE = 0x0005240E, 0x00033FE0           # WeaponTypeUnarmed, Machete
ATTACK_DAMAGE, BASH_DAMAGE = 35, 26                 # perk entry points, as Iron Fist and Basher
HAS_PERK, HAS_KEYWORD = 448, 560                    # condition functions
ADD_PERK_EFFECT, ADD_PERK_ENCH = 0x001F4423, 0x001F4425   # vanilla chain to copy
VANILLA_PERK = struct.pack("<I", 0x001F4166)
CLAW_GROUND = r"Weapons\Machete\SacrificalBlade.nif"
CLAW_BOUNDS = struct.pack("<6h", -4, -3, -1, 5, 40, 1)
CLAW_PREVIEW = 0x00020D51                           # the machete's preview transform
DAMAGE = 2.0


def claws():
    """Records for the claw items, by type."""
    vanilla = {formid: dict(fields) for _, formid, fields in esp.records(str(GAME), {"MGEF", "ENCH"})
               if formid in (ADD_PERK_EFFECT, ADD_PERK_ENCH)}
    data = vanilla[ADD_PERK_EFFECT]["DATA"]
    if data.count(VANILLA_PERK) != 1:
        raise SystemExit("FAIL: the vanilla add-perk effect is not as expected")
    effect = record("MGEF", OWN_CLAW_EFFECT, b"".join([
        text("EDID", "PAXClawAddPerk"), text("FULL", "PAX Claw"),
        sub("DATA", data.replace(VANILLA_PERK, struct.pack("<I", OWN_CLAW_PERK))),
        sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = record("ENCH", OWN_CLAW_ENCH, b"".join([
        text("EDID", "PAXClawEnch"), sub("OBND", bytes(12)), text("FULL", "Claw Gauntlet"),
        sub("ENIT", vanilla[ADD_PERK_ENCH]["ENIT"]),
        u32("EFID", OWN_CLAW_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    in_suit = [condition(WORN_HAS_KEYWORD, ARMOR_TYPE_POWER)]
    entries = [(ATTACK_DAMAGE, [in_suit, [condition(HAS_KEYWORD, UNARMED)], []]),
               (BASH_DAMAGE, [in_suit, []])]
    body = [text("EDID", "PAXClawPerk"), text("FULL", "PAX Claw"),
            text("DESC", "Punches and bashes hit harder."), sub("DATA", bytes((0, 0, 1, 0, 1)))]
    for number, (entry, tabs) in enumerate(entries):
        body += [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((entry, 3, len(tabs))))]
        for tab, conditions in enumerate(tabs):
            if conditions:
                body += [sub("PRKC", bytes((tab,)))] + conditions
        body += [sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", number)),
                 sub("EPFD", struct.pack("<f", DAMAGE)), sub("PRKF", b"")]
    damage = record("PERK", OWN_CLAW_PERK, b"".join(body))
    research = record("PERK", OWN_RESEARCH, b"".join([
        text("EDID", "PAXClawResearch"), text("FULL", "PAX Claw Research"),
        text("DESC", "You know how to build a claw gauntlet."), sub("DATA", bytes((0, 0, 1, 0, 1)))]))
    armor, addons = [], []
    for n, (variant, worn, ground, bounds) in enumerate(CLAWS):
        armo, arma = 0x01000820 + 2 * n, 0x01000821 + 2 * n
        slots = u32("BOD2", 1 << (CLAW_SLOT - 30))
        model = "PAX\\Test\\%s.nif" % worn
        armor.append(record("ARMO", armo, b"".join([
            text("EDID", "PAXClaw" + variant), sub("OBND", struct.pack("<6h", *bounds) if bounds else CLAW_BOUNDS), u32("PTRN", CLAW_PREVIEW),
            text("FULL", "PAX Claw " + variant), u32("EITM", OWN_CLAW_ENCH), text("MOD2", ground or CLAW_GROUND),
            slots, u32("RNAM", HUMAN_RACE), u32("KSIZ", 1) + u32("KWDA", ARMOR_TYPE_POWER),
            text("DESC", ""), sub("INDX", bytes(2)), u32("MODL", arma),
            sub("DATA", struct.pack("<IfI", 0, 0.0, 100)), sub("FNAM", struct.pack("<HHI", 0, 0, 0))])))
        addons.append(record("ARMA", arma, b"".join([
            text("EDID", "PAXClaw%sAA" % variant), slots, u32("RNAM", HUMAN_RACE), sub("DNAM", bytes(12)),
            text("MOD2", model), text("MOD3", model), u32("MODL", POWER_ARMOR_RACE)])))
    recipe = record("COBJ", OWN_CLAW_RECIPE, b"".join([
        text("EDID", "PAXClawRecipe"), sub("FVPA", struct.pack("<4I", MACHETE, 1, STEEL, 1)),
        text("DESC", "A claw gauntlet built around a ritual blade."), condition(HAS_PERK, OWN_RESEARCH),
        u32("CNAM", 0x01000820), u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))
    return {"MGEF": [effect], "ENCH": [ench], "ARMO": armor, "ARMA": addons, "COBJ": [recipe],
            "PERK": [damage, research]}


RAIDER_ARM_MOD, T60_ARM_MOD = 0x00137B7F, 0x00055F93  # OMOD PA_Raider_RArm, PA_T60_RArm
RAIDER_RIGHT_ARM = 0x00184180                       # keyword ma_PA_Raider_RArm
ARM_ATTACH_POINT = 0x00055F8E                       # ap_PowerArmor_RArmMod
ARM_SWAPS = [  # editor id, name, vanilla mod whose model it uses; append only (form IDs from 0x850)
    ("PAXSpikeArm", "PAX Spike Arm (T-60 look)", T60_ARM_MOD),
    ("PAXRaiderArm", "PAX Raider Arm", RAIDER_ARM_MOD),
]


def arm_swaps():
    """Arm model mods and their recipes. DATA is the vanilla Raider arm mod's, unchanged, so the
    attach point, child slots and added keywords match; only the model differs."""
    vanilla = {formid: dict(fields) for _, formid, fields in esp.records(str(GAME), {"OMOD"})
               if formid in (RAIDER_ARM_MOD, T60_ARM_MOD)}
    data = vanilla[RAIDER_ARM_MOD]["DATA"]
    if struct.unpack_from("<I", data, 16)[0] != ARM_ATTACH_POINT:
        raise SystemExit("FAIL: the vanilla Raider arm mod is not on the expected attach point")
    mods, recipes = [], []
    for n, (edid, name, source) in enumerate(ARM_SWAPS):
        omod, cobj = 0x01000850 + 2 * n, 0x01000851 + 2 * n
        mods.append(record("OMOD", omod, b"".join([
            text("EDID", edid), text("FULL", name), text("DESC", "Arm swap test."),
            sub("MODL", vanilla[source]["MODL"]), sub("DATA", data),
            u32("MNAM", RAIDER_RIGHT_ARM)])))
        recipes.append(record("COBJ", cobj, b"".join([
            text("EDID", edid + "Recipe"), sub("FVPA", struct.pack("<2I", STEEL, 1)),
            text("DESC", ""), u32("CNAM", omod), u32("INTV", 1)])))
    return mods, recipes


RAIDER_LEFT_LEG, RAIDER_LEG_MOD = 0x00140C55, 0x00137B7E   # ARMO, OMOD PA_Raider_LLeg
LEG_LINING, LEG_PAINT = 0x0018418B, 0x00077D3A      # Welded Plate, and the vanilla leg's null mod
LEG_STEEL = 3                                       # test amount, beside the welding aluminum
TEDDY_BEAR = 0x00059B14                             # MISC TeddyBear, the junk this leg wears
# Our model: build it with scripts/nif/writeleg.py and put it at this path under Meshes in the mod.
SPIKE_LEG_MODEL = r"PAX\Armor\ScrappyLeftLeg.nif"
OWN_LEG_MOD, OWN_LEG, OWN_LEG_RECIPE = 0x01000860, 0x01000861, 0x01000862
LEG_HEALTH, LEG_ARMOR, LEG_ENERGY = 200, 50, 25    # as crafted, before the lining
LEG_NAME = "Scrappy Raider Left Leg"
PA_NAMING, OWN_NAMING = 0x00188160, 0x01000863     # INNR dn_PowerArmor and our copy of it
NAME_SWAPS = {"Raider Power": "Scrappy Raider", "Raider Power II": "Scrappy Raider"}
INTERFACE = GAME.with_name("Fallout4 - Interface.ba2")


def english_strings():
    """The base game's English string table, {id: text}, read from the interface archive."""
    with open(INTERFACE, "rb") as f:
        magic, _, kind, count, names_at = struct.unpack("<4sI4sIQ", f.read(24))
        if magic != b"BTDX" or kind != b"GNRL":
            raise SystemExit("FAIL: unexpected interface archive")
        entries = [struct.unpack("<I4sIIQIII", f.read(36)) for _ in range(count)]
        f.seek(names_at)
        names = [f.read(struct.unpack("<H", f.read(2))[0]).decode("latin1").lower() for _ in range(count)]
        entry = entries[names.index("strings\\fallout4_en.strings")]
        offset, packed, size = entry[4], entry[5], entry[6]
        f.seek(offset)
        data = zlib.decompress(f.read(packed)) if packed else f.read(size)
    total = struct.unpack_from("<I", data)[0]
    start = 8 + 8 * total
    out = {}
    for i in range(total):
        key, at = struct.unpack_from("<II", data, 8 + 8 * i)
        out[key] = data[start + at:data.index(b"\0", start + at)]
    return out


def naming(formid=OWN_NAMING, edid="PAXScrapNaming", swaps=NAME_SWAPS):
    """Our copy of the power armor naming rules, with the Raider words changed."""
    words = english_strings()
    fields = next(fields for _, formid, fields in esp.records(str(GAME), {"INNR"}) if formid == PA_NAMING)
    body, swapped = [], set()
    for tag, data in fields:
        if tag == "EDID":
            body.append(text("EDID", edid))
        elif tag == "WNAM":
            word = words.get(struct.unpack("<I", data)[0], b"")
            old = word.decode("cp1252")
            if old in swaps:
                swapped.add(old)
                word = swaps[old].encode("cp1252")
            body.append(sub("WNAM", word + b"\0"))
        else:
            body.append(sub(tag, data))
    if swapped != set(swaps):
        raise SystemExit("FAIL: the naming rules do not hold the Raider words")
    return record("INNR", formid, b"".join(body))


RIGHT_LEG_MODEL = r"PAX\Armor\ScrappyRightLeg.nif"
PLASTIC = 0x0001FAB7                                # component, for the flamingo
COOKING_POT, HUBCAP = 0x00059ABA, 0x0007E941        # the right leg's junk (it wears a frying pan)
# health, armor, energy as crafted; welded-lining mod; vanilla welding recipe; extra steel
LIMB = (LEG_HEALTH, LEG_ARMOR, LEG_ENERGY, LEG_LINING, "co_PA_Raider_Leg_Lining_B", LEG_STEEL)
TORSO = (400, 200, 100, 0x0018418E, "co_PA_Raider_Torso_Lining_B", 8)   # 500 / 220 / 100 welded
ARM = (LEG_HEALTH, LEG_ARMOR, LEG_ENERGY, 0x0018418A, "co_PA_Raider_Arm_Lining_B", LEG_STEEL)
# Every piece: Raider II protection, about two and a half times its health. The helmet welds to
# 250 / 120 / 50.
HELM = (200, 100, 50, 0x00184189, "co_PA_Raider_Helmet_Lining_B", 6)
HEADLAMP = 0x001CFE4B                       # OMOD PA_Raider_Helmet_Headlamp, in the vanilla helmet
TOOTH_BLADE = 0x0022576E                    # the loose sacrificial blade mod taken off Kremvh's Tooth
BLADED_NAMING = 0x0100086D                  # its names read "Scrappy Raider Bladed"
BLADED_SWAPS = {"Raider Power": "Scrappy Raider Bladed", "Raider Power II": "Scrappy Raider Bladed"}
POWER_FIST = 0x0011B336                     # WEAP PowerFist
ALARM_CLOCK, BASEBALL_GLOVE = 0x00059B27, 0x00059A77   # MISC, worn behind the bladed arm's shoulder
DOG_BOWL, LUNCHBOX = 0x00059A7E, 0x001E55E5            # MISC, behind the brick arm's shoulder
DOUBLE_BARREL = 0x00092217                  # WEAP DoubleBarrelShotgun, for the torso's guns
BRICK_NAMING = 0x01000893
BRICK_SWAPS = {"Raider Power": "Scrappy Raider Brick", "Raider Power II": "Scrappy Raider Brick"}
LEGS = [  # records (model mod, piece, recipe), vanilla piece and its mod, our model, editor ids, name, junk
    ((OWN_LEG_MOD, OWN_LEG, OWN_LEG_RECIPE), RAIDER_LEFT_LEG, RAIDER_LEG_MOD, SPIKE_LEG_MODEL,
     ("PAXScrapLegModel", "PAXScrapLegLeft", "PAXScrapLegRecipe"), LEG_NAME,
     ((TEDDY_BEAR, 1),), LIMB),
    ((0x01000864, 0x01000865, 0x01000866), 0x00140C56, 0x00137B80, RIGHT_LEG_MODEL,
     ("PAXScrapLegModelRight", "PAXScrapLegRight", "PAXScrapLegRecipeRight"),
     "Scrappy Raider Right Leg", ((COOKING_POT, 1), (HUBCAP, 1)), LIMB),
    # The torso wears a road sign and a lawn flamingo, which are no inventory items: metal for the
    # sign and plastic for the bird. One shotgun stands for the guns built into it.
    ((0x01000867, 0x01000868, 0x01000869), 0x00140C57, 0x00137B7C, r"PAX\Armor\ScrappyTorso.nif",
     ("PAXScrapTorsoModel", "PAXScrapTorso", "PAXScrapTorsoRecipe"),
     "Scrappy Raider Torso", ((PLASTIC, 6), (DOUBLE_BARREL, 1)), TORSO),
    ((0x0100086A, 0x0100086B, 0x0100086C), 0x00140C53, 0x00137B7F, r"PAX\Armor\ScrappyBladedArm.nif",
     ("PAXScrapBladedModel", "PAXScrapBladedArm", "PAXScrapBladedRecipe"),
     "Scrappy Raider Bladed Right Arm", ((TOOTH_BLADE, 1), (ALARM_CLOCK, 1), (BASEBALL_GLOVE, 1)), ARM),
    ((0x01000890, 0x01000891, 0x01000892), 0x00140C52, 0x00137B7D, r"PAX\Armor\ScrappyBrickArm.nif",
     ("PAXScrapBrickModel", "PAXScrapBrickArm", "PAXScrapBrickRecipe"),
     "Scrappy Raider Brick Left Arm", ((POWER_FIST, 1), (DOG_BOWL, 1), (LUNCHBOX, 1)), ARM),
    # The helmet wears a road sign, no inventory item: the extra steel in HELM pays for it.
    ((0x010008A0, 0x010008A1, 0x010008A2), 0x00140C54, 0x00137B7B, r"PAX\Armor\ScrappyHelmet.nif",
     ("PAXScrapHelmetModel", "PAXScrapHelmet", "PAXScrapHelmetRecipe"),
     "Scrappy Raider Helmet", (), HELM, (HEADLAMP,)),
]


# The station draws from the workshop too, and takes whichever matching piece it likes.
RECIPE_WARNING = ("Uses up a Raider piece, yours or one in the workshop. Nothing from it carries "
                  "over. Keep any you value out of both.")


def crafted_leg(ids, piece, vanilla_mod, model, edids, name, junk, stats, kept_mods=()):
    """A new leg, torso, arm or helmet, its model mod and its recipe."""
    own_mod, own, own_recipe = ids
    health_, armor_, energy_, lining, weld_recipe, steel = stats
    def vanilla(kind, wanted):
        return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)
    mod = dict(vanilla("OMOD", vanilla_mod))
    omod = record("OMOD", own_mod, b"".join([
        text("EDID", edids[0]), text("FULL", "Scrap Leg Frame"), text("DESC", ""),
        text("MODL", model), sub("DATA", mod["DATA"])]))
    # One default combination: no keywords, the included mods (7 bytes each).
    included = (own_mod, lining, LEG_PAINT) + kept_mods
    combination = (struct.pack("<II", len(included), 0) + bytes(4) + struct.pack("<hBBH", -1, 1, 0, 0)
                   + b"".join(struct.pack("<IBBB", m, 0, 0, 1) for m in included))
    body, seen = [], set()
    for tag, data in vanilla("ARMO", piece):
        seen.add(tag)
        if tag == "EDID":
            body.append(text("EDID", edids[1]))
        elif tag == "FULL":
            body.append(text("FULL", name))
            if "Bladed" in name:                    # worn effects: the Tooth's bleed and poison
                body.append(u32("EITM", OWN_TOOTH_ENCH))
            if "Brick" in name:                     # harder punches that ignore some armor
                body.append(u32("EITM", OWN_BRICK_ENCH))
            if name.endswith("Torso"):              # the guns' script
                body.append(u32("EITM", OWN_VOLLEY_ENCH))
        elif tag == "DESC":
            body.append(text("DESC", ""))
        elif tag == "DATA":
            value, weight, health = struct.unpack("<IfI", data)
            body.append(sub(tag, struct.pack("<IfI", value, weight, health_)))
        elif tag == "FNAM":
            body.append(sub(tag, struct.pack("<H", armor_) + data[2:]))
        elif tag == "DAMA":
            pairs = [struct.unpack_from("<II", data, i) for i in range(0, len(data), 8)]
            body.append(sub(tag, b"".join(struct.pack("<II", kind, energy_
                                                      if kind == ENERGY else amount) for kind, amount in pairs)))
        elif tag == "INRD":
            body.append(u32("INRD", BLADED_NAMING if "Bladed" in name else
                            BRICK_NAMING if "Brick" in name else OWN_NAMING))
        elif tag == "OBTE":
            body += [u32("OBTE", 1), sub("OBTS", combination)]
        elif tag != "OBTS":
            body.append(sub(tag, data))
    if not {"DATA", "FNAM", "DAMA", "OBTE", "STOP"} <= seen:
        raise SystemExit("FAIL: the vanilla Raider leg record is not as expected")
    armo = record("ARMO", own, b"".join(body))
    # The cost of welding it: the components of the vanilla Welded Plate recipe, plus steel.
    weld = next((dict(fields)["FVPA"] for _, _, fields in esp.records(str(GAME), {"COBJ"})
                 if esp.edid(fields) == weld_recipe), None)
    if weld is None:
        raise SystemExit("FAIL: the vanilla welding recipe was not found")
    # The matching Raider piece is used up too: the recipe is an upgrade, not armor from nothing.
    parts = struct.pack("<2I", STEEL, steel) + b"".join(struct.pack("<2I", *item) for item in junk + ((piece, 1),))
    recipe = record("COBJ", own_recipe, b"".join([
        text("EDID", edids[2]), sub("FVPA", weld + parts),
        text("DESC", RECIPE_WARNING), u32("CNAM", own),
        u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))
    return omod, armo, recipe


COPPER, LEATHER, CLOTH = 0x0001FA9C, 0x0001FAAE, 0x001223C7        # components
ADHESIVE, ALUMINUM, SCREWS = 0x0001FAA5, 0x0001FA91, 0x0003D294
# Backup recipes for the junk the scrappy pieces ask for, in case it gets scrapped. Each costs
# several times what the item scraps into, so finding one stays the better deal.
BACKUPS = [  # editor id, vanilla item made, cost; append only (form IDs from 0x870)
    ("PAXStitchTeddy", TEDDY_BEAR, ((CLOTH, 10), (LEATHER, 3), (ADHESIVE, 3))),   # scraps: cloth 3, leather 1
    ("PAXHammerPot", 0x00059ABA, ((STEEL, 10), (COPPER, 3))),                     # scraps: steel 2, copper 1
    ("PAXHammerHubcap", 0x0007E941, ((ALUMINUM, 8), (STEEL, 4), (SCREWS, 4))),    # scraps: aluminum 2, screws 2
]


def backups():
    return [record("COBJ", 0x01000870 + n, b"".join([
        text("EDID", edid), sub("FVPA", b"".join(struct.pack("<2I", *part) for part in cost)),
        text("DESC", "A stand-in for one lost to the scrap pile."), u32("CNAM", item),
        u32("BNAM", CHEMLAB), u32("FNAM", RECIPE_UTILITY), u32("INTV", 1)]))
        for n, (edid, item, cost) in enumerate(BACKUPS)]


OWN_TOOTH_SPELL, OWN_TOOTH_PERK, OWN_TOOTH_EFFECT, OWN_TOOTH_ENCH = 0x01000880, 0x01000881, 0x01000882, 0x01000883
TOOTH_ENCHANTS = (0x0009733E, 0x00085700)     # Kremvh's Tooth: EnchWeapModBleed, its legendary poison
KNUCKLE_SPELL = 0x0014615A                    # SpellPA_RustyKnuckles, a spell delivered by a hit
APPLY_ON_HIT = (51, 10)                       # perk entry point and function, as Rusty Knuckles' perk


def tooth_effects():
    """What wearing the bladed arm does: a hidden perk whose punches carry the Tooth's bleed and
    poison, granted by a constant enchantment on the piece. No script."""
    wanted = {KNUCKLE_SPELL, ADD_PERK_EFFECT, ADD_PERK_ENCH, *TOOTH_ENCHANTS}
    vanilla = {formid: fields for _, formid, fields in esp.records(str(GAME), {"MGEF", "ENCH", "SPEL"})
               if formid in wanted}
    if set(vanilla) != wanted:
        raise SystemExit("FAIL: a vanilla record for the Tooth's effects was not found")
    hit = dict(vanilla[KNUCKLE_SPELL])
    # The weapon enchantments' own effect entries, unchanged: same effects, strength and duration.
    effects = []
    for ench in TOOTH_ENCHANTS:
        copied = [sub(tag, data) for tag, data in vanilla[ench] if tag in ("EFID", "EFIT", "CTDA")]
        if not copied:
            raise SystemExit("FAIL: a Tooth enchantment holds no effect")
        effects += copied
    spell = record("SPEL", OWN_TOOTH_SPELL, b"".join([
        text("EDID", "PAXToothHit"), sub("OBND", bytes(12)), text("FULL", "Tooth Blade"),
        sub("ETYP", hit["ETYP"]), text("DESC", ""), sub("SPIT", hit["SPIT"])] + effects))
    # Weapon tab (1 of 3): unarmed attacks only.
    perk_ = record("PERK", OWN_TOOTH_PERK, b"".join([
        text("EDID", "PAXToothPerk"), text("FULL", "Tooth Blade"),
        text("DESC", "Punches cause bleeding and poison."), sub("DATA", bytes((0, 0, 1, 0, 1))),
        sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((*APPLY_ON_HIT, 3))),
        sub("PRKC", bytes((1,))), condition(HAS_KEYWORD, UNARMED),
        sub("EPFT", b"\x05"), sub("EPFB", bytes(2)), u32("EPFD", OWN_TOOTH_SPELL), sub("PRKF", b"")]))
    data = dict(vanilla[ADD_PERK_EFFECT])["DATA"]
    if data.count(VANILLA_PERK) != 1:
        raise SystemExit("FAIL: the vanilla add-perk effect is not as expected")
    effect = record("MGEF", OWN_TOOTH_EFFECT, b"".join([
        text("EDID", "PAXToothAddPerk"), text("FULL", "Tooth Blade"),
        sub("DATA", data.replace(VANILLA_PERK, struct.pack("<I", OWN_TOOTH_PERK))),
        sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = record("ENCH", OWN_TOOTH_ENCH, b"".join([
        text("EDID", "PAXToothEnch"), sub("OBND", bytes(12)), text("FULL", "Tooth Blade"),
        sub("ENIT", dict(vanilla[ADD_PERK_ENCH])["ENIT"]),
        u32("EFID", OWN_TOOTH_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return spell, perk_, effect, ench


OWN_BRICK_PERK, OWN_BRICK_EFFECT, OWN_BRICK_ENCH = 0x01000894, 0x01000895, 0x01000896
# Perk entries, both "multiply value" on unarmed attacks: attack damage up, and the target's damage
# resistance down (entry 37, as the vanilla PlayerPerk's melee armor penetration).
BRICK_ENTRIES = ((ATTACK_DAMAGE, 1.25), (37, 0.75))


def brick_effects():
    """What wearing the brick arm does: a hidden perk (harder punches that ignore some armor),
    granted by a constant enchantment on the piece. No script."""
    vanilla = {formid: dict(fields) for _, formid, fields in esp.records(str(GAME), {"MGEF", "ENCH"})
               if formid in (ADD_PERK_EFFECT, ADD_PERK_ENCH)}
    body = [text("EDID", "PAXBrickPerk"), text("FULL", "Brick Ram"),
            text("DESC", "Punches hit harder and ignore some armor."), sub("DATA", bytes((0, 0, 1, 0, 1)))]
    for number, (entry, value) in enumerate(BRICK_ENTRIES):
        body += [sub("PRKE", bytes((2, 0, 0))), sub("DATA", bytes((entry, 3, 3))),
                 sub("PRKC", bytes((1,))), condition(HAS_KEYWORD, UNARMED),
                 sub("EPFT", b"\x01"), sub("EPFB", struct.pack("<H", number)),
                 sub("EPFD", struct.pack("<f", value)), sub("PRKF", b"")]
    perk_ = record("PERK", OWN_BRICK_PERK, b"".join(body))
    data = vanilla[ADD_PERK_EFFECT]["DATA"]
    if data.count(VANILLA_PERK) != 1:
        raise SystemExit("FAIL: the vanilla add-perk effect is not as expected")
    effect = record("MGEF", OWN_BRICK_EFFECT, b"".join([
        text("EDID", "PAXBrickAddPerk"), text("FULL", "Brick Ram"),
        sub("DATA", data.replace(VANILLA_PERK, struct.pack("<I", OWN_BRICK_PERK))),
        sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = record("ENCH", OWN_BRICK_ENCH, b"".join([
        text("EDID", "PAXBrickEnch"), sub("OBND", bytes(12)), text("FULL", "Brick Ram"),
        sub("ENIT", vanilla[ADD_PERK_ENCH]["ENIT"]),
        u32("EFID", OWN_BRICK_EFFECT), sub("EFIT", struct.pack("<fII", 0.0, 0, 0))]))
    return perk_, effect, ench


# The torso's blast: our own copy of the double barrel, one weak pellet a shot.
VOLLEY_GUN, VOLLEY_AIM = 0x010008B2, 0x010008B1    # 8B0 was a short-lived sound record
DOUBLE_BARREL_AIM = 0x0001F63E              # AMDL DoubleBarrelShotgun_AM, cone 12 degrees
DAMAGE_AT, VANILLA_DAMAGE, VOLLEY_DAMAGE = 67, 45, 5       # offset of the damage in a weapon's DNAM
# A script's shot does not spread, so the script fires one pellet from each of several points.
PELLETS_AT, VANILLA_PELLETS, VOLLEY_PELLETS = 28, 8, 1     # offset of the projectile count in FNAM
VANILLA_CONE, VOLLEY_CONE = 12.0, 24.0      # the aim model's least and most cone of fire


def volley_gun():
    """A weapon only the volley script fires (fo4-pax PAX:VolleyProof). It has no object
    templates, mods or naming rules: nothing but the base shot."""
    def vanilla(kind, wanted):
        return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)
    aim = []
    for tag, data in vanilla("AMDL", DOUBLE_BARREL_AIM):
        if tag == "EDID":
            data = b"PAXVolleyAim\0"
        elif tag == "DNAM":
            if struct.unpack_from("<2f", data) != (VANILLA_CONE, VANILLA_CONE):
                raise SystemExit("FAIL: the shotgun's aim model is not as expected")
            data = struct.pack("<2f", VOLLEY_CONE, VOLLEY_CONE) + data[8:]
        aim.append(sub(tag, data))
    body = []
    for tag, data in vanilla("WEAP", DOUBLE_BARREL):
        if tag in ("APPR", "OBTE", "OBTF", "OBTS", "STOP", "INRD") or \
                (tag == "FULL" and any(b.startswith(b"FULL") for b in body)):
            continue
        if tag == "EDID":
            data = b"PAXVolleyGun\0"
        elif tag == "FULL":                 # the master's names are string table numbers
            data = b"PAX Torso Guns\0"
        elif tag == "DESC":
            data = b"\0"
        elif tag == "DNAM":
            if struct.unpack_from("<H", data, DAMAGE_AT)[0] != VANILLA_DAMAGE:
                raise SystemExit("FAIL: the double barrel's damage is not where expected")
            data = data[:DAMAGE_AT] + struct.pack("<H", VOLLEY_DAMAGE) + data[DAMAGE_AT + 2:]
        elif tag == "FNAM":
            if data[PELLETS_AT] != VANILLA_PELLETS:
                raise SystemExit("FAIL: the pellet count is not where expected")
            data = data[:PELLETS_AT] + bytes((VOLLEY_PELLETS,)) + data[PELLETS_AT + 1:]
        elif tag == "WAMD":
            if struct.unpack("<I", data)[0] != DOUBLE_BARREL_AIM:
                raise SystemExit("FAIL: the double barrel has another aim model")
            data = struct.pack("<I", VOLLEY_AIM)
        body.append(sub(tag, data))
    return record("AMDL", VOLLEY_AIM, b"".join(aim)), record("WEAP", VOLLEY_GUN, b"".join(body))


# The torso guns as a worn effect: a constant enchantment on the Scrappy torso whose magic effect
# runs our script (fo4-pax PAX:TorsoVolley), the way the Medic Pump torso mod runs its own.
OWN_VOLLEY_EFFECT, OWN_VOLLEY_ENCH = 0x010008C0, 0x010008C1
MEDIC_EFFECT, MEDIC_ENCH = 0x001C67F4, 0x0007C716   # PA_MedicPumpEffect, EnchPA_MedicPump
VOLLEY_SCRIPT = "PAX:TorsoVolley"


def attached_script(name):
    """A VMAD field attaching one script with no properties: version 6, object format 2, one
    script, its name, status 0, no properties."""
    return sub("VMAD", struct.pack("<hhHH", 6, 2, 1, len(name)) + name.encode() + struct.pack("<BH", 0, 0))


def torso_effects():
    def vanilla(kind, wanted):
        return next(fields for _, formid, fields in esp.records(str(GAME), {kind}) if formid == wanted)
    medic = dict(vanilla("MGEF", MEDIC_EFFECT))
    if not medic["VMAD"].startswith(struct.pack("<hhH", 6, 2, 1)):
        raise SystemExit("FAIL: the Medic Pump's script attachment is not laid out as expected")
    effect = record("MGEF", OWN_VOLLEY_EFFECT, b"".join([
        text("EDID", "PAXTorsoVolleyEffect"), attached_script(VOLLEY_SCRIPT), text("FULL", "Torso Guns"),
        sub("DATA", medic["DATA"]), sub("SNDD", b""), sub("DNAM", bytes(4))]))
    ench = dict(vanilla("ENCH", MEDIC_ENCH))
    if struct.unpack("<I", ench["EFID"])[0] != MEDIC_EFFECT:
        raise SystemExit("FAIL: the Medic Pump's enchantment is not as expected")
    worn = record("ENCH", OWN_VOLLEY_ENCH, b"".join([
        text("EDID", "PAXTorsoVolleyEnch"), sub("OBND", bytes(12)), text("FULL", "Torso Guns"),
        sub("ENIT", ench["ENIT"]), u32("EFID", OWN_VOLLEY_EFFECT), sub("EFIT", ench["EFIT"])]))
    return effect, worn


def build():
    armor, addons = [], []
    for n, (edid, name, slot, model, piece) in enumerate(ITEMS):
        armo, arma = 0x01000800 + 2 * n, 0x01000801 + 2 * n   # 01: our own records (one master)
        slots = u32("BOD2", 1 << (slot - 30))
        keywords = u32("KSIZ", 1) + u32("KWDA", ARMOR_TYPE_POWER) if piece else b""
        armor.append(record("ARMO", armo, b"".join([
            text("EDID", edid), sub("OBND", SHIELD_BOUNDS if model == SHIELD else GROUND_BOUNDS), u32("PTRN", GROUND_PREVIEW), text("FULL", name),
            u32("EITM", OWN_ENCH) if edid == PROOF else b"", text("MOD2", SHIELD_GROUND if model == SHIELD else GROUND),
            slots, u32("RNAM", HUMAN_RACE), keywords, text("DESC", ""), sub("INDX", bytes(2)), u32("MODL", arma),
            sub("DATA", struct.pack("<IfI", 0, 0.0, 100 if piece else 0)), sub("FNAM", struct.pack("<HHI", 50 if edid == PROOF else 0, 0, 0)),
            sub("DAMA", struct.pack("<II", ENERGY, 30)) if edid == PROOF else b""])))
        addons.append(record("ARMA", arma, b"".join([
            text("EDID", edid + "AA"), slots, u32("RNAM", HUMAN_RACE), sub("DNAM", bytes(12)),
            text("MOD2", model), text("MOD3", model), u32("MODL", POWER_ARMOR_RACE)])))
    drawback, perks, recipe = extras()
    claw = claws()
    swaps, swap_recipes = arm_swaps()
    leg_mods, legs, leg_recipes = map(list, zip(*(crafted_leg(*spec) for spec in LEGS)))
    tooth_spell, tooth_perk, tooth_effect, tooth_ench = tooth_effects()
    brick_perk, brick_effect, brick_ench = brick_effects()
    volley_aim, volley_weapon = volley_gun()
    torso_effect, torso_ench = torso_effects()
    groups = [("MGEF", claw["MGEF"] + [tooth_effect, brick_effect, torso_effect]), ("ENCH", [drawback] + claw["ENCH"] + [tooth_ench, brick_ench, torso_ench]),
              ("SPEL", [tooth_spell]), ("AMDL", [volley_aim]), ("WEAP", [volley_weapon]), ("ARMO", armor + claw["ARMO"] + legs),
              ("ARMA", addons + claw["ARMA"]), ("COBJ", [recipe] + claw["COBJ"] + swap_recipes + leg_recipes + backups()),
              ("PERK", perks + claw["PERK"] + [tooth_perk, brick_perk]), ("OMOD", swaps + leg_mods), ("INNR", [naming(), naming(BLADED_NAMING, "PAXBladedNaming", BLADED_SWAPS),
                                                      naming(BRICK_NAMING, "PAXBrickNaming", BRICK_SWAPS)])]
    count = sum(len(r) for _, r in groups) + len(groups)        # records and groups
    header = record("TES4", 0, b"".join([
        sub("HEDR", struct.pack("<fiI", 1.0, count, 0x8A0)), text("CNAM", "PAX test"),
        text("MAST", "Fallout4.esm"), sub("DATA", bytes(8))]), flags=0x200)
    return header + b"".join(group(tag, records) for tag, records in groups)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Downloads/PAX-Test1.zip"
    if out.exists():
        sys.exit("%s exists; remove it or name another file" % out)
    with zipfile.ZipFile(out, "x", zipfile.ZIP_DEFLATED) as z:
        z.writestr("PAXTest1.esp", build())
    print(out)

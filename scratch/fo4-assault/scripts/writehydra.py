#!/usr/bin/env python3
"""Write the Hydraulic frame on the robot body (experiment, 2026-12-03). Standard library.

  python3 -I writehydra.py EXTRACTED OUTDIR [TIER: 10 Hydraulic (default), 09 Voltaic, 01 Actuated; w10 w09 w05 w01 the Wasteland plate frames]

The Automatron Hydraulic parts (assaultronconstruction*armor_10) are skinned to the same robot skeleton as the robot body. Each is mapped into the body's assembled
space through a bone they share (hydraplace.py; checked to 0.00 units against the factory plates), then given the body's shift; the arm pieces then follow the arm fit
(writebody.arm_fit) so they ride on the fitted arm. Weights are the robot's, mapped to the human bones as for the body. Five models on the Marine wetsuit container:
chest (front, rear, waist), left and right arm, left and right leg. Head and hands are left out. Game-derived output: keep it out of every repo."""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n  # noqa: E402
import fitlib as F  # noqa: E402
import writeframe as WF  # noqa: E402
import writelegs as WL  # noqa: E402
import writebody as WB  # noqa: E402
import hydraplace as H  # noqa: E402
import makecuff as MC  # noqa: E402

# tier suffix of the game's part files -> (model name prefix, chest parts). Only the Hydraulic has a waist ring.
TIERS = {"10": ("AssaultHydra", ("frontarmor", "reararmor", "waistarmor")), "09": ("AssaultVoltaic", ("frontarmor", "reararmor")),
         "01": ("AssaultActuated", ("frontarmor", "reararmor"))}


# The Wasteland plate tiers (the rough frames): "wNN" keys, parts `assaultronwasteland<slot>armor_NN.nif`. A slot a tier lacks is left out.
WASTE_ROOT = "meshes/actors/dlc01/robot/parts/assaultron/"
for _t in ("10", "09", "05", "01"):
    TIERS["w" + _t] = ("AssaultRough" + _t, ("frontarmor", "reararmor"))
TIERS["w01"] = ("AssaultRough01", ("frontarmor", "reararmor", "waistarmor"))      # only Primal (Wasteland 01) has a waist plate ("Mid Primal Plate"); owner 2026-12-04: add it


# Kits: the Rust Devils' patchworks, a Wasteland tier per slot (read from the actors' object templates, Alexandria fo4-parts-index). Key "kNAME".
KITS = {"kdevil": ("AssaultDevil", {"frontarmor": "04", "reararmor": "01",         # the Devil kit with Primal's flat rear (the true Devil rear, 03, is an open spiked frame)
                                    "armleftarmor": "01", "armrightarmor": "04", "leftlegarmor": "02", "rightlegarmor": "05"}),
        "kdevil03": ("AssaultDevil03", {"frontarmor": "04", "reararmor": "03", "armleftarmor": "01", "armrightarmor": "04", "leftlegarmor": "02", "rightlegarmor": "05"}),
        "kraider": ("AssaultRaider", {"frontarmor": "05", "reararmor": "04", "armleftarmor": "02", "armrightarmor": "02", "leftlegarmor": "06", "rightlegarmor": "06"}),
        "kgorgon": ("AssaultGorgon", {"frontarmor": "09", "reararmor": "08", "armleftarmor": "10", "armrightarmor": "09", "leftlegarmor": "10", "rightlegarmor": "10"}),
        "kfury": ("AssaultFury", {"frontarmor": "04", "reararmor": "08", "armleftarmor": "09", "armrightarmor": "09", "leftlegarmor": "10", "rightlegarmor": "10"}),
        "ksuccubus": ("AssaultSuccubus", {"frontarmor": "08", "reararmor": "07", "armleftarmor": "06", "armrightarmor": "08", "leftlegarmor": "01", "rightlegarmor": "06"})}
for _k, (_pre, _) in KITS.items():
    TIERS[_k] = (_pre, ("frontarmor", "reararmor"))


# Rear plate pulled forward: depth scaled about the torso's back edge (y = REAR_EDGE), so a boom holding the plate off the torso shortens. Per kit key.
REAR_EDGE = -7.0
REAR_SQUASH = {"kfury": 0.5}


def part_path(nm, tier):
    if tier in KITS:
        return part_path(nm, "w" + KITS[tier][1][nm])
    if tier.startswith("w"):
        return os.path.expanduser("~/Games/assault-build/extracted/wasteland-all/" + WASTE_ROOT + "assaultronwasteland%s_%s.nif" % (nm, tier[1:]))
    return H.ROBOT + "assaultronconstruction%s_%s.nif" % (nm, tier)


# Extra parts in a slot's model, from another tier (owner, 2026-12-03: the Raider's shoulder cap, tier 02, on top of Fury's arms): kit key -> slot -> tier.
EXTRA = {"kfury": {"armleftarmor": "02", "armrightarmor": "02"}}
# The forearm piece per frame (owner, 2026-12-03: "put some of the options on different models, I can look at the various ones and say which looks best"):
# ("plate", scale): the Raider arm piece (tier 02) shrunk onto the forearm; ("metal", "lite" | "mid" | "heavy"): the vanilla metal armor's forearm (no elbow piece).
CUFF_BY_KIT = {"w10": ("metal", "heavy"), "w09": ("metal", "heavy"), "kgorgon": ("metal", "heavy"), "kfury": ("metal", "heavy"),       # the higher-end frames (owner, 2026-12-03)
               "w01": ("metal", "lite"), "kdevil": ("metal", "lite"), "kraider": ("metal", "lite")}                                  # the lower-end frames
GLOW = True                 # Voltaic's electric glow: the part's animated effect shape, copied with its shader and UV-scroll controllers
CUFF_MODE = "plate"                 # "plate": the Raider arm piece (tier 02) shrunk onto the right forearm; "ring": the generated band (makecuff.py), too smooth and plain (owner, 2026-12-03)
PLATE_TIER = "02"
PLATE_SCALE = 0.6                   # fixed (None: sized so its inner surface sits on the sleeve, which was 0.77: about 70% of the forearm; the owner wanted about half)
EXTRA_SCALE = {"kfury": 0.85}       # the added part scaled about the shoulder joint (owner, 2026-12-03: "a shade", about 15%, so it clears the 09 arm's spikes)


def models(tier):
    pre, chest = TIERS[tier]
    # every rough frame (a Wasteland tier or a kit) carries Primal's waist plate: it is the only Wasteland waist piece the robot workbench has (owner, 2026-12-04)
    if (tier.startswith("w") or tier in KITS) and tier != "w01" and "waistarmor" not in chest:
        chest = chest + (("waistarmor", "w01"),)
    extra = EXTRA.get(tier, {})
    arm = lambda nm: (nm,) + (((nm, "w" + extra[nm]),) if nm in extra else ())
    return ((pre + "Chest", chest), (pre + "ArmLeft", arm("armleftarmor")), (pre + "ArmRight", arm("armrightarmor")),
            (pre + "LegLeft", ("leftlegarmor",)), (pre + "LegRight", ("rightlegarmor",)))


LEG_AXIS_X = 9.3            # the leg's middle line, as the leg fit has it (fitlib.HX)
HIP_KEEP = 1.0              # how much of the hardware's distance from that line stays at hip and thigh height (1.0 = none pulled in)
HIP_FROM, HIP_TO, HIP_FADE = -42.0, -105.0, 6.0     # the pull-in runs from here down to there, fading over this many units at each end


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def pull_in(p):
    """The Hydraulic leg hardware (hip motor disc, rails, hoses) pulled toward the leg's line at hip and thigh height. The human arm hangs straight down at the
    side, the Assaultron's is held out, and at rest the hand passed through the disc (owner, 2026-12-03). Distance from the line is scaled by HIP_KEEP,
    fading to nothing above and below."""
    side = -1.0 if p[0] < 0 else 1.0
    d = abs(p[0]) - LEG_AXIS_X
    if d <= 0:
        return p
    w = smooth((HIP_FROM - p[2]) / HIP_FADE) * smooth((p[2] - HIP_TO) / HIP_FADE)
    return [side * (LEG_AXIS_X + d * (1.0 - (1.0 - HIP_KEEP) * w)), p[1], p[2]]


def forearm_plate(bi, bases, left_arm, arm_info, plate_scale=None):
    """The Raider's arm piece (tier PLATE_TIER) shrunk onto the right forearm (owner, 2026-12-03: the generated ring was smooth and plain; "re-use the upper arm
    on the raider frame and shrink it down"). The piece is fitted onto the arm as for any frame, then moved as a whole: the point on the upper arm's axis nearest
    its middle goes to the forearm axis at MC.CUFF_AT, turned by the angle between the two axes, scaled so that its inner surface (the 10th percentile of its
    distance from the axis) sits just off the sleeve. Skinned rigidly to the forearm's swing bone. Same material and texture as the frame's plating."""
    path = part_path("armrightarmor", "w" + PLATE_TIER)
    pn = n.Nif(path)
    f2, _, _ = H.to_assembled(pn, bases)
    left_frame = lambda v: left_arm(F.mirror(f2(v)))[0]          # the right piece's vertex in the left arm's fitted frame
    Hs, He, fh = arm_info["Hs"], arm_info["He"], arm_info["fh"]
    uh = F.norm(F.sub(He, Hs))
    pts = [left_frame(v) for s in pn.shapes() for v in s["verts"]]
    c = [sum(p[a] for p in pts) / len(pts) for a in range(3)]
    a = F.add(Hs, F.mul(uh, F.dot(F.sub(c, Hs), uh)))               # the point on the upper arm's axis nearest the piece's middle
    dist = lambda p: math.dist(p, F.add(Hs, F.mul(uh, F.dot(F.sub(p, Hs), uh))))
    r_in = sorted(dist(p) for p in pts)[len(pts) // 10]
    u, v_ = MC.basis(fh)
    radii = MC.surface_radii(list(n.Nif(os.path.join(os.path.expanduser("~/Games/assault-build/extracted"), "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif")).shapes())[0]["verts"],
                             He, fh, u, v_, MC.CUFF_AT, MC.SEGMENTS)
    scale = plate_scale or PLATE_SCALE or max(0.3, min(0.8, (sum(radii) / len(radii) + 0.6) / r_in))
    rot = F.rot_to(uh, fh)
    centre = F.add(He, F.mul(fh, MC.CUFF_AT))
    T = lambda q: F.add(centre, F.mul(rot(F.sub(q, a)), scale))
    print("  forearm plate (tier %s): inner radius %.1f -> sleeve %.1f, scale %.2f, %d vertices" % (PLATE_TIER, r_in, sum(radii) / len(radii), scale, len(pts)))
    out = []
    for sn in range(len(list(pn.shapes()))):
        kind = pn.blocks[WF.raw_shape(pn, nth=sn)["shader"]][0]
        if kind != "BSLightingShaderProperty":
            continue
        plan = lambda kk, mid, tris, pts=None: ((lambda vv: (F.mirror(T(left_frame(vv))), 0)), None)
        vv, tt, sh = WF.build_geometry([(path, plan)], bi, sn, True)
        vv = [(p, uv, nm, tn, bt, [(bi["RArm_ForeArm1_skin"], 1.0)]) for p, uv, nm, tn, bt, _ in vv]
        tt, turned = WF.fix_winding(vv, tt)
        out.append({"kind": "frame", "name": "AssaultForearmPlate%d" % sn, "vertices": vv, "tris": tt, "shader_from": sh})
    return out


FOREARM_LOOK = "barrel"      # the winner (owner, 2026-12-03: Primal's looked best); "recolour" is the other option (needs makeforearm.py: FOREARM_RECOLOUR=1 build.sh)
FOREARM_LOOK_BY_KIT = {}     # per-frame overrides, for comparing looks on different frames
# "barrel": the frame's own material (so it takes paint), UVs wrapped round the forearm from the middle of the flattest large UV island of Warmonger's back drum, at the plating's
# texel density (owner: "use a pattern from the middle of a larger piece and wrap it in that")
#   # "recolour": the metal armor's own UVs with our recoloured copy of its material (makeforearm.py); "frame": the frame's own material, UVs projected (streaky in game)
# The heavy forearm's spike (owner, 2026-12-03: "leave the metal spike itself in the original"): a hooked ring (7), a spine along the forearm (28) and the blade tip beyond the wrist (9).
# They keep the vanilla material and UVs; the rest of the forearm takes the barrel wrap. Part numbers as plate_item counts them (n.all_parts order).
SPIKE_PARTS = {"heavy": {7, 9, 28, 17, 20, 18, 19}}      # the spike's ring, spine and tip, and the four clasps that hold it on (two at each end)
SPIKE_LOOK = "recolour"      # "original": the vanilla material (brown); "recolour": its own UVs with the recoloured, less saturated copy (makeforearm.py) (owner: "un-brown it")
ELBOW_MARGIN = 2.0         # a metal armor part whose middle is not this far past the elbow joint along the forearm is the elbow piece, and is left out


def barrel_look():
    """(UV centre, texels per unit, UV extent) of the flattest large UV island of Warmonger's rear drum (tier 10): the island with the most area per triangle among those
    at least half as big as the biggest. A drum's outer face is one smooth sheet, so it is plain metal and big enough to hold the forearm's patch."""
    pn = n.Nif(part_path("reararmor", "w10"))
    best = None
    for sn, shape in enumerate(pn.shapes()):
        rs = WF.raw_shape(pn, nth=sn)
        if pn.blocks[rs["shader"]][0] != "BSLightingShaderProperty":
            continue
        uvs = [struct.unpack("<2e", WF.decode(r, rs["stride"])[1]) for r in rs["raw"]]
        V, tris = shape["verts"], [tuple(t) for t in shape["tris"]]
        islands = []
        for g in WF.components(tris):
            T = [tris[i] for i in g]
            area = sum(math.sqrt(sum(c * c for c in F.cross(F.sub(V[t[1]], V[t[0]]), F.sub(V[t[2]], V[t[0]])))) / 2 for t in T)
            edges = [(a, b) for t in T for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))]
            d3 = sum(math.dist(V[a], V[b]) for a, b in edges)
            duv = sum(math.dist(uvs[a], uvs[b]) for a, b in edges)
            us, vs = [uvs[i][0] for t in T for i in t], [uvs[i][1] for t in T for i in t]
            islands.append({"area": area, "tris": len(T), "dens": duv / d3 if d3 else 0.005, "u": (min(us), max(us)), "v": (min(vs), max(vs))})
        top = max(i["area"] for i in islands)
        pick = max((i for i in islands if i["area"] >= top / 2), key=lambda i: i["area"] / i["tris"])
        if best is None or pick["area"] > best["area"]:
            best = pick
    centre = ((best["u"][0] + best["u"][1]) / 2, (best["v"][0] + best["v"][1]) / 2)
    print("  barrel island: %d triangles, area %.0f, uv centre (%.3f %.3f), extent %.3f x %.3f, %.4f texels per unit" % (
        best["tris"], best["area"], *centre, best["u"][1] - best["u"][0], best["v"][1] - best["v"][0], best["dens"]))
    return centre, best["dens"], (best["u"][1] - best["u"][0], best["v"][1] - best["v"][0])


def metal_forearm(kind, body_nif, arm_info, look, mode=None):
    """The vanilla metal armor's right forearm (farmr_<kind>_1: the player's own armor, skinned to the player's bones, so it needs no fitting), without its elbow
    piece: only the loose parts whose middle lies past the elbow joint along the forearm axis. Vanilla vertex bytes, weights and material."""
    path = os.path.join(os.path.expanduser("~/Games/assault-build/extracted/metalarm/meshes/armor/metal"), "farmr_%s_1.nif" % kind)
    nodes = {body_nif.av_object(i)[0]: i for i, (k, _, _) in enumerate(body_nif.blocks) if k == "NiNode"}
    He, fh = arm_info["He"], arm_info["fh"]
    src = n.Nif(path)
    rs = WF.raw_shape(src, "FArm")
    material = src.string(struct.unpack_from("<i", WF.block_of(src, rs["shader"]), 4)[0])

    def rule(info):
        keep = set()
        for p in info:
            c = [(lo + hi) / 2 for lo, hi in p["box"]]
            if F.dot(F.sub(F.mirror(c), He), fh) >= ELBOW_MARGIN:      # the right arm's part, in the left arm's frame
                keep.add(p["k"])
        return keep
    spike = SPIKE_PARTS.get(kind, set())
    item = WF.plate_item(path, lambda info: rule(info) - spike, (material, "AssaultForearmMetal"), nodes, prefix="FArm")
    extra = []
    if spike:
        sp = WF.plate_item(path, lambda info: rule(info) & spike, (material, "AssaultForearmSpike"), nodes, prefix="FArm")
        if SPIKE_LOOK == "recolour":
            sp["material"] = "Materials\\Assault\\ForearmMetal.BGSM"
        extra = [sp]                                           # the vanilla UVs and weights, whichever material
        print("  forearm spike (%s): %d parts, %d vertices, material %s" % (kind, sp["kept"], sp["count"], sp["material"]))
    mode = mode or FOREARM_LOOK
    if mode == "recolour":
        item["material"] = "Materials\\Assault\\ForearmMetal.BGSM"
        print("  forearm metal armor (%s): kept %d of %d parts, %d vertices, material %s (recoloured, its own UVs)" % (kind, item["kept"], item["of"], item["count"], item["material"]))
        return [item] + extra
    # the frame's own plating (owner, 2026-12-03: "the same texture as the main metal pieces"): its material and shader, and UVs projected round the forearm at the
    # plates' own texel density from a plain spot of their texture, with the seam on the inner side (against the body)
    spot, (fnif, fshader), dens = look[:2], look[2], look[3]
    if mode == "barrel":                                      # the barrel's island: its centre, its texel density, shrunk if the forearm's patch (about 22 x 18 units) would not fit
        spot, dens, ext = barrel_look()
        dens = min(dens, 0.9 * ext[0] / (2 * math.pi * 3.5), 0.9 * ext[1] / 18.0)
    item["nif"], item["shader"], item["no_colour"] = fnif, fshader, True
    item["material"] = fnif.string(struct.unpack_from("<i", WF.block_of(fnif, fshader), 4)[0])
    outer = F.sub([-1.0, 0.0, 0.0], F.mul(fh, F.dot([-1.0, 0.0, 0.0], fh)))          # the left arm's outer side, square to the forearm
    ua = F.norm(outer)
    va = F.cross(fh, ua)
    stride = len(item["body"]) // item["count"]
    body = bytearray(item["body"])
    for i, p in enumerate(item["points"]):
        rel = F.sub(F.mirror(list(p)), He)
        d = F.dot(rel, fh)
        perp = F.sub(rel, F.mul(fh, d))
        theta = math.atan2(F.dot(perp, va), F.dot(perp, ua))                              # 0 on the outer side; the seam is on the inner side
        struct.pack_into("<2e", body, i * stride + 8, spot[0] + dens * theta * 3.5, spot[1] + dens * (d - MC.CUFF_AT))
    item["body"] = bytes(body)
    print("  forearm metal armor now in the frame's own material %s at %.4f texels per unit (stride %d)" % (item["material"], dens, stride))
    print("  forearm metal armor (%s): kept %d of %d parts, %d vertices, material %s" % (kind, item["kept"], item["of"], item["count"], material))
    return [item] + extra


def main():
    root, outdir = sys.argv[1], sys.argv[2]
    tier = sys.argv[3] if len(sys.argv) > 3 else "10"
    os.makedirs(outdir, exist_ok=True)
    body_nif = n.Nif(os.path.join(root, "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif"))
    bi = WL.skin_index(body_nif)
    bases = H.bases()
    left_arm, arm_info = WB.arm_fit(root, body_nif)
    cuffed = tier.startswith(("w", "k"))                  # the rough Rust Devils frames get a metal cuff on the right forearm; Actuated, Voltaic and Hydraulic do not
    body_verts = list(body_nif.shapes())[0]["verts"]
    right_arm = lambda v: (F.mirror(left_arm(F.mirror(v))[0]), 0)
    for model, parts in models(tier):
        items = []
        uv_med = None
        glow = []
        for k, entry in enumerate(parts):
            nm, ptier = entry if isinstance(entry, tuple) else (entry, tier)
            path = part_path(nm, ptier)
            if not os.path.exists(path):
                print("  %s / %s: this tier has none" % (model, nm))
                continue
            pn = n.Nif(path)
            f_ass, shared, spread = H.to_assembled(pn, bases)

            shrink = EXTRA_SCALE.get(tier) if isinstance(entry, tuple) and nm in ("armleftarmor", "armrightarmor") else None      # only the added arm cap is scaled
            Hs = arm_info["Hs"]

            def scaled(res, side, shrink=shrink):
                if not shrink:
                    return res
                c = Hs if side < 0 else [-Hs[0], Hs[1], Hs[2]]          # the shoulder joint, on this side
                return ([c[a] + shrink * (res[0][a] - c[a]) for a in range(3)], res[1])

            def plan(kk, mid, tris, pts=None, nm=nm, f_ass=f_ass):
                if nm == "armleftarmor":
                    return (lambda v: scaled(left_arm(f_ass(v)), -1)), None
                if nm == "armrightarmor":
                    return (lambda v: scaled(right_arm(f_ass(v)), 1)), None
                sq = REAR_SQUASH.get(tier) if nm == "reararmor" else None
                if sq:
                    def pulled(v, f_ass=f_ass, sq=sq):
                        p = f_ass(v)
                        y = REAR_EDGE + (p[1] - REAR_EDGE) * sq if p[1] < REAR_EDGE else p[1]
                        return ([p[0], y, p[2] * WB.ZS + WB.ZT], 0)
                    return pulled, None
                return (lambda v: ([f_ass(v)[0], f_ass(v)[1], f_ass(v)[2] * WB.ZS + WB.ZT], 0)), None

            for sn in range(len(list(pn.shapes()))):      # a part may hold several shapes (Voltaic has two), each with its own material
                rs0 = WF.raw_shape(pn, nth=sn)
                kind = pn.blocks[rs0["shader"]][0]
                if kind == "BSEffectShaderProperty" and GLOW:      # Voltaic's first shape is an animated glow (effect shader, UV-scroll controllers): copied as an effect item
                    gv, gt, _ = WF.build_geometry([(path, plan)], bi, sn, True)
                    if "Leg" in model:
                        gv = [(pull_in(list(vv[0])),) + tuple(vv[1:]) for vv in gv]
                    gt, turned = WF.fix_winding(gv, gt)
                    print("  %s / %s #%d: glow, %d vertices, %d triangles (effect shader, turned %d round)" % (model, nm, sn, len(gv), len(gt), turned))
                    glow.append({"kind": "effect", "name": "%sGlow%d" % (model, len(glow)), "vertices": gv, "tris": gt, "src": pn, "shader": rs0["shader"], "alpha": rs0["alpha"]})
                    continue
                if kind != "BSLightingShaderProperty":
                    print("  %s / %s #%d: left out (%s)" % (model, nm, sn, kind))
                    continue
                v, t, sh = WF.build_geometry([(path, plan)], bi, sn, True)
                if "Leg" in model:
                    v = [(pull_in(list(vv[0])),) + tuple(vv[1:]) for vv in v]
                t, turned = WF.fix_winding(v, t)
                print("  %s / %s #%d: %d vertices, %d triangles (via %s, turned %d round)" % (model, nm, sn, len(v), len(t), shared[0], turned))
                items.append({"kind": "frame", "name": ("%sShape%d" % (model, k)) + ("_%d" % sn if sn else ""), "vertices": v, "tris": t, "shader_from": sh})
                if uv_med is None and v and t:            # the look of this frame's plating: the UV centre of its largest flat face (a big plate, not a seam or a detail)
                    area = lambda tr: math.sqrt(sum(c * c for c in F.cross(F.sub(v[tr[1]][0], v[tr[0]][0]), F.sub(v[tr[2]][0], v[tr[0]][0])))) / 2
                    big = max(t, key=area)
                    uvs = [struct.unpack("<2e", v[i][1]) for i in big]
                    edges = ((big[0], big[1]), (big[1], big[2]), (big[2], big[0]))
                    d3 = sum(math.dist(v[a][0], v[b][0]) for a, b in edges)
                    duv = sum(math.dist(struct.unpack("<2e", v[a][1]), struct.unpack("<2e", v[b][1])) for a, b in edges)
                    uv_med = (sum(a for a, _ in uvs) / 3, sum(b for _, b in uvs) / 3, sh, duv / d3 if d3 > 0 else 0.004)      # spot, shader, texels per unit
        mode, arg = CUFF_BY_KIT.get(tier, ("plate", None)) if CUFF_MODE == "plate" else ("ring", None)
        if cuffed and model.endswith("ArmRight") and items and mode == "plate":
            items += forearm_plate(bi, bases, left_arm, arm_info, arg)
        elif cuffed and model.endswith("ArmRight") and items and mode == "metal":
            items += metal_forearm(arg, body_nif, arm_info, uv_med, FOREARM_LOOK_BY_KIT.get(tier))
        elif cuffed and model.endswith("ArmRight") and items and uv_med:
            cv, ct = MC.cuff(body_verts, arm_info, bi["RArm_ForeArm1_skin"], uv_med[:2], right=True)
            ct, turned = WF.fix_winding(cv, ct)
            print("  %s / cuff: turned %d round" % (model, turned))
            items.append({"kind": "frame", "name": model + "Cuff", "vertices": cv, "tris": ct, "shader_from": uv_med[2]})
        items += glow                       # the effect items come after the lit frame (the first item must be a frame)
        if not items:                       # a slot this tier lacks: no empty model
            print("  %s: nothing to write" % model)
            continue
        WF.write_piece(body_nif, items, model, os.path.join(outdir, model + ".nif"))


if __name__ == "__main__":
    main()

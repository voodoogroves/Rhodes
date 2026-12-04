#!/usr/bin/env python3
"""Write the Assaultron chassis: the robot's own torso, legs and arms as a body-slot suit (prototype, owner's direction 2026-12-03). Standard library.

  python3 -I writebody.py EXTRACTED OUTDIR            (EXTRACTED holds wet/ and stealth-dominator/, see build.sh)

The game's own parts (dlc01_torsoassaultron, dlc01_legsassaultron, dlc01_armleft/rightassaultron, vanilla vertex for vertex) moved into the body's
space by one plain shift: the robot is the player's height (114 neck to feet), so z' = z * 1.015 - 120.6 and x, y unchanged. Bone weights are the
robot's, each robot bone mapped to its human twin (writeframe.BONES). Three shapes, each with its own vanilla Assaultron material and UVs
(torso, legs, arms), on the Marine wetsuit container as writeframe.py writes its pieces. Worn in the body slot, it hides the player's body.
Writes OUTDIR/AssaultChassis.nif. Game-derived output: keep it out of every repo."""
import glob
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n  # noqa: E402
import writeframe as WF  # noqa: E402
import writelegs as WL  # noqa: E402
import fitlib as F  # noqa: E402
import wrapmock as W  # noqa: E402

WF.BONES["LUPPERARM"] = "LArm_UpperArm_skin"
WF.BONES["RUPPERARM"] = "RArm_UpperArm_skin"


# The robot's upper-arm parts are rigid, so they ride the swing bone, not the twist bones (UpperTwist1 and 2 exist for smooth forearm roll; a rigid part
# on one is swung round the arm's axis in a block, which flung the arm's shell away from the tube).
WF.BONES.update({"LUpperArmTwist": "LArm_UpperArm_skin", "RUpperArmTwist": "RArm_UpperArm_skin",
                 "LUpperArmShoulderTwist": "LArm_UpperArm_skin", "RUpperArmShoulderTwist": "RArm_UpperArm_skin"})


class Bones(dict):
    """The frame's bone map, with a fallback by name for the armor plates' bones (the side from the first letter, the job from the name)."""
    def __missing__(self, name):
        side = name[0] if name[0] in "LR" else None
        low = name.lower()
        job = ("UpperLeg", "Thigh_skin") if "upperleg" in low else ("LowerLeg", "Calf_skin") if "lowerleg" in low else None
        if side and "foot" in low:
            return side + "Leg_Foot"
        if side and "toe" in low:
            return side + "Leg_Toe1"
        if side and job:
            return side + "Leg_" + job[1]
        if side and ("upperarm" in low or "shoulder" in low):
            return side + "Arm_UpperTwist2_skin"
        if side and "forearm" in low:
            return side + "Arm_ForeArm1_skin"
        if side and "clavicle" in low:
            return side + "Arm_Collarbone_skin"
        for key, human in (("chest", "Chest_skin"), ("spine1", "Spine1_skin"), ("spine2", "Spine2_skin"), ("pelvis", "Pelvis_skin")):
            if key in low:
                return human
        raise KeyError(name)


WF.BONES = Bones(WF.BONES)
ZS, ZT = 1.015, -120.6


def place(v):
    return ([v[0], v[1], v[2] * ZS + ZT], 0)


def joint_origins(nif):
    """Each bone's origin in skin space, from the model's skin data (BSSkin::BoneData: per bone a bounding sphere, then the skin-to-bone rotation,
    translation and scale): where a joint really pivots."""
    import struct
    kinds = [k for k, _, _ in nif.blocks]
    o = nif.blocks[kinds.index("BSSkin::Instance")][1]
    _, data, cnt = struct.unpack_from("<iiI", nif.d, o)
    names = [nif.av_object(r)[0] for r in struct.unpack_from("<%di" % cnt, nif.d, o + 12)]
    p = nif.blocks[data][1] + 4
    out = {}
    for name in names:
        R = struct.unpack_from("<9f", nif.d, p + 16)
        T = struct.unpack_from("<3f", nif.d, p + 52)
        sc = struct.unpack_from("<f", nif.d, p + 64)[0]
        out[name] = [-(R[a] * T[0] + R[3 + a] * T[1] + R[6 + a] * T[2]) / sc for a in range(3)]
        p += 68
    return out


def anchors(nif, shape, upper, fore, shift):
    """Shoulder, elbow and wrist-end of one arm (left side), from its bone weights: the upper arm's near end, the joint between the two
    groups, the forearm's far end."""
    rs = WF.raw_shape(nif)
    bones = shape["bones"]
    up, fo = [], []
    for i, v in enumerate(shape["verts"]):
        w = WF.decode(rs["raw"][i], rs["stride"])[5]
        u = sum(x for b, x in w if bones[b] in upper)
        f = sum(x for b, x in w if bones[b] in fore)
        (up if u > 0.6 else fo if f > 0.6 else []).append(shift(v))
    mean = lambda L: [sum(p[a] for p in L) / len(L) for a in range(3)]
    d = F.norm(F.sub(mean(fo), mean(up)))
    pu = sorted(up, key=lambda p: F.dot(p, d))
    pf = sorted(fo, key=lambda p: F.dot(p, d))
    k, m = max(3, len(up) // 12), max(3, len(fo) // 12)
    return mean(pu[:k]), mean(pu[-k:] + pf[:m]), mean(pf[-m:]), fo


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


ARM_FIT = {}      # the shoulder narrowing the torso must share with the arm (set by arm_fit)
BLEND = 3.0       # the elbow blend: this far each side of the joint plane, along the upper arm


TORSO_FROM = -38.0        # the torso is narrowed from here up to the shoulder joint's height


def torso_fit(v):
    """The robot torso (and the chest plates) narrowed at the shoulders so its shoulder sockets sit over the human shoulder joints, where the fitted
    arm now pivots: x scaled by Hs/Rs (about 0.78) at the shoulder's height, tapering to nothing at TORSO_FROM."""
    p = [v[0], v[1], v[2] * ZS + ZT]
    k = 1.0 - (1.0 - ARM_FIT["shoulder_k"]) * smooth((p[2] - TORSO_FROM) / (ARM_FIT["shoulder_z"] - TORSO_FROM))
    p[0] *= k
    return (p, 0)


def bone_axis(nif, bone):
    """A bone's own x axis (along its limb) in skin space: the first row of its skin-to-bone rotation in the skin data."""
    import struct
    kinds = [k for k, _, _ in nif.blocks]
    o = nif.blocks[kinds.index("BSSkin::Instance")][1]
    _, data, cnt = struct.unpack_from("<iiI", nif.d, o)
    names = [nif.av_object(r)[0] for r in struct.unpack_from("<%di" % cnt, nif.d, o + 12)]
    p = nif.blocks[data][1] + 4 + 68 * names.index(bone)
    return list(struct.unpack_from("<3f", nif.d, p + 16))


def principal_axis(points, away_from):
    """The long axis of a point cloud (power iteration on its covariance), pointing away from `away_from`."""
    c = [sum(p[a] for p in points) / len(points) for a in range(3)]
    cov = [[sum((p[i] - c[i]) * (p[j] - c[j]) for p in points) / len(points) for j in range(3)] for i in range(3)]
    v = [1.0, 0.3, 0.2]
    for _ in range(80):
        v = F.norm([sum(cov[i][j] * v[j] for j in range(3)) for i in range(3)])
    return v if F.dot(v, F.sub(c, away_from)) >= 0 else [-x for x in v]


def arm_fit(root, body_nif):
    """The robot arm fitted to the human arm in two pieces (owner, 2026-12-03: the arms did not line up). The robot's arm mesh is a long upper arm
    (25 units) and a 6 unit stub where the hand or weapon mounts; the human's is 19.5 and 17.4. The upper arm is compressed so the robot's elbow
    lands on the human elbow and turned onto its direction; the stub is turned onto the human forearm's direction at that elbow. A smooth blend
    joins them. Returns a function for the left arm (the right is its mirror) and the stub's far end in body space."""
    rn = n.Nif(WL.find(root, "dlc01_armleftassaultron.nif"))
    rshape = list(rn.shapes())[0]
    shift = lambda v: [v[0], v[1], v[2] * ZS + ZT]
    rj, hj = joint_origins(rn), joint_origins(body_nif)
    Rs, Re = shift(rj["LUPPERARM"]), shift(rj["LForearm1"])             # the robot's shoulder and elbow joints
    Hs, He, Hw = hj["LArm_UpperArm_skin"], hj["LArm_ForeArm1"], hj["LArm_Hand"]       # the human's shoulder, elbow and wrist joints
    _, _, Rw, stub = anchors(rn, rshape, {"LUpperArmTwist", "LUpperArmShoulderTwist", "LClavicleTwist", "LUPPERARM"}, {"LForearm1"}, shift)   # the stub
    ur, uh = F.norm(F.sub(Re, Rs)), F.norm(F.sub(He, Hs))
    # The stub is aligned by the robot FOREARM BONE'S OWN AXIS (owner, 2026-12-03: the elbow pointed out, then went the wrong way). In the robot's rig
    # the forearm bone continues the upper arm in a straight line (its axis is within 1.5 degrees of it), while the human forearm bends 31 degrees
    # forward at the elbow: the stub turns by the difference, about 35 degrees. Aligning by the mesh (centre of mass, then long axis) turned it 50 and
    # 45 degrees: too far, and the wrong way at the wrist.
    ax = bone_axis(rn, "LForearm1")
    fr, fh = F.norm([ax[0], ax[1], ax[2] * ZS]), F.norm(F.sub(Hw, He))
    Lr, Lh = math.dist(Rs, Re), math.dist(Hs, He)
    rot_u, rot_f = F.rot_to(ur, uh), F.rot_to(fr, fh)
    print("  arm fit: robot upper %.1f forearm %.1f -> human upper %.1f forearm %.1f; turns %.0f and %.0f degrees" % (
        Lr, math.dist(Re, Rw), Lh, math.dist(He, Hw), math.degrees(math.acos(max(-1, min(1, F.dot(ur, uh))))), math.degrees(math.acos(max(-1, min(1, F.dot(fr, fh)))))))

    def fn(v):
        p = [v[0], v[1], v[2] * ZS + ZT]
        q = F.sub(p, Rs)
        s = F.dot(q, ur)
        up = F.add(Hs, F.add(rot_u(F.sub(q, F.mul(ur, s))), F.mul(uh, s * Lh / Lr)))
        q2 = F.sub(p, Re)
        s2 = F.dot(q2, fr)
        fo = F.add(He, F.add(rot_f(F.sub(q2, F.mul(fr, s2))), F.mul(fh, s2)))
        w = smooth(0.5 + F.dot(F.sub(p, Re), ur) / (2 * BLEND))
        return ([up[a] * (1 - w) + fo[a] * w for a in range(3)], 0)

    ds = sorted(F.dot(F.sub(p, Re), fr) for p in stub)
    far_d = ds[int(len(ds) * 0.995)]          # how far along the forearm bone's axis, from the elbow, the fitted stub reaches
    print("  stub aligned by the robot forearm bone's axis, turned %.0f degrees onto the human forearm; reaches %.1f units along it (bone length %.1f)" % (
        math.degrees(math.acos(max(-1, min(1, F.dot(fr, fh))))), far_d, math.dist(He, Hw)))
    return fn, {"He": He, "fh": fh, "far_d": far_d, "L": math.dist(He, Hw), "Hs": Hs}


SLEEVE_FROM, SLEEVE_TO = 0.84, 1.16       # the wetsuit's forearm, from just past the robot arm's end (0.89) to the wrist, along the arm (0 shoulder, 1 wrist)
PLATES = (("AssaultPlateChest", (("frontarmorassaultron.nif",), ("reararmorassaultron.nif",))),
          ("AssaultPlateArmLeft", (("armleftassaultronarmor.nif",),)), ("AssaultPlateArmRight", (("armrightassaultronarmor.nif",),)),
          ("AssaultPlateLegLeft", (("legleftarmorassaultronupper.nif", "legleftarmorassaultronlow.nif"),)),
          ("AssaultPlateLegRight", (("legrightarmorassaultronupper.nif", "legrightarmorassaultronlow.nif"),)))


def clip_plane(vertices, tris, point, normal):
    """Keep what lies on the normal's side of a plane (vertex tuples); triangles across it are split, a new vertex copying the nearer end."""
    vertices = list(vertices)
    d = lambda i: F.dot(F.sub(vertices[i][0], point), normal)
    out, cache = [], {}

    def cut(a, b):
        key = (min(a, b), max(a, b))
        if key not in cache:
            da, db = d(a), d(b)
            t = da / (da - db)
            src = vertices[a] if t < 0.5 else vertices[b]
            pa, pb = vertices[a][0], vertices[b][0]
            vertices.append(([pa[k] + t * (pb[k] - pa[k]) for k in range(3)],) + tuple(src[1:]))
            cache[key] = len(vertices) - 1
        return cache[key]

    for tri in tris:
        inside = [d(i) >= 0 for i in tri]
        k = sum(inside)
        if k == 3:
            out.append(tri)
        elif k:
            odd = inside.index(k == 1)
            a, b, c = tri[odd], tri[(odd + 1) % 3], tri[(odd + 2) % 3]
            ab, ac = cut(a, b), cut(a, c)
            out += [(a, ab, ac)] if k == 1 else [(ab, b, c), (ab, c, ac)]
    used = sorted({i for t in out for i in t})
    idx = {i: j for j, i in enumerate(used)}
    return [vertices[i] for i in used], [tuple(idx[i] for i in t) for t in out]


SLEEVE_EASE = 4.0           # the sleeve eases from the stub's bone into its own weights over this many units along the forearm
SLEEVE_OVERLAP = 3.0        # the sleeve runs this far under the end of the stub, along the forearm axis, so no gap shows
SLEEVE_PAST_WRIST = 8.0     # and ends this far past the wrist joint (the wetsuit's forearm stops at the wrist)


def sleeves(body_nif, bi, info):
    """The wetsuit's own forearms (its geometry, weights, UVs and material), from the end of the robot stub to the wrist. Everything is measured on the
    FOREARM BONE'S axis (elbow joint to hand joint), not the shoulder-to-wrist line: the cut is a plane square to that axis (owner, 2026-12-03), the
    overlap and the weight easing are lengths along it."""
    He, fh = info["He"], info["fh"]
    d_cut = info["far_d"] - SLEEVE_OVERLAP
    d_end = info["L"] + SLEEVE_PAST_WRIST
    shape = list(body_nif.shapes())[0]
    rs = WF.raw_shape(body_nif)
    dec = [WF.decode(r, rs["stride"]) for r in rs["raw"]]
    verts = shape["verts"]

    def along(p):
        q = p if p[0] < 0 else [-p[0], p[1], p[2]]            # the left arm's frame
        d = F.dot(F.sub(q, He), fh)
        return q, d, math.dist(q, F.add(He, F.mul(fh, d)))

    keep = set()
    for i, p in enumerate(verts):
        q, d, r = along(p)
        if d_cut - 5.0 <= d <= d_end and r < 9.0 and q[0] < -9.0:       # reaches past the cut so the plane makes the edge
            keep.add(i)
    used = sorted(keep)
    idx = {i: j for j, i in enumerate(used)}
    tris = [tuple(idx[i] for i in t) for t in shape["tris"] if all(i in keep for i in t)]
    out = [dec[i] for i in used]
    parts = []
    for left in (True, False):
        ids = [i for i, p in enumerate(out) if (p[0][0] < 0) == left]
        idx2 = {i: j for j, i in enumerate(ids)}
        vv = [out[i] for i in ids]
        tt = [tuple(idx2[i] for i in t) for t in tris if all(i in idx2 for i in t)]
        pt = F.add(He, F.mul(fh, d_cut))
        nm = list(fh)
        if not left:
            pt, nm = [-pt[0], pt[1], pt[2]], [-nm[0], nm[1], nm[2]]
        parts.append(clip_plane(vv, tt, pt, nm))
    out, tris = WL.merge(parts)
    fixed = []
    for p, uv, nm_, tn, bt, wts in out:
        left_side = p[0] < 0
        d = along(p)[1]
        e = smooth((d - d_cut) / SLEEVE_EASE)
        stub_bone = bi[("L" if left_side else "R") + "Arm_ForeArm1_skin"]
        mixed = {stub_bone: 1.0 - e}
        for b, w in wts:
            mixed[b] = mixed.get(b, 0.0) + w * e
        top = sorted(mixed.items(), key=lambda kv: -kv[1])[:4]
        tot = sum(w for _, w in top) or 1.0
        fixed.append((p, uv, nm_, tn, bt, [(b, w / tot) for b, w in top if w > 0]))
    print("  sleeves: %d vertices, %d triangles, cut square to the forearm axis %.1f units from the elbow" % (len(fixed), len(tris), d_cut))
    return fixed, tris, (body_nif, rs["shader"])


COLLAR_FROM, COLLAR_HALF = -13.0, 6.5      # the wetsuit's neck: from this height up, and this far each side (not the shoulders)


def collar(body_nif):
    """The wetsuit's own neck, so the bare neck joins the robot torso at the back as well as the front (owner, 2026-12-03: "a bit more collar")."""
    shape = list(body_nif.shapes())[0]
    rs = WF.raw_shape(body_nif)
    dec = [WF.decode(r, rs["stride"]) for r in rs["raw"]]
    keep = {i for i, p in enumerate(shape["verts"]) if p[2] >= COLLAR_FROM and abs(p[0]) <= COLLAR_HALF}
    used = sorted(keep)
    idx = {i: j for j, i in enumerate(used)}
    tris = [tuple(idx[i] for i in t) for t in shape["tris"] if all(i in keep for i in t)]
    print("  collar: %d vertices, %d triangles" % (len(used), len(tris)))
    return [dec[i] for i in used], tris, (body_nif, rs["shader"])


def housing_parts(path):
    """The loose parts of a robot arm model whose bone is the clavicle: the shoulder housing, which belongs to the torso side."""
    nf = n.Nif(path)
    shape = list(nf.shapes())[0]
    rs = WF.raw_shape(nf)
    found = set()
    for k, (sh, tris) in enumerate(n.all_parts(nf), 1):
        tot = {}
        for i in {i for t in tris for i in t}:
            for b, w in WF.decode(rs["raw"][i], rs["stride"])[5]:
                tot[shape["bones"][b]] = tot.get(shape["bones"][b], 0.0) + w
        if tot and "Clavicle" in max(tot, key=tot.get):
            found.add(k)
    return found


TEST_FRAMES = ()          # the A/B test frames are retired (owner, 2026-12-03: A, half the collarbone share, looked best and the block held); add (name, share) pairs to test again
COLLAR_SHARE = 0.5        # the share of the housing's far-out weight that follows the collarbone (the chosen test A)
HOUSING_NEAR, HOUSING_FAR = 10.0, 20.0     # the shoulder housing follows the chest next to the body (x below the first) and the collarbone out at the arm (x above the second)


def repoint_ball(vertices, bi, kmax=None):
    """A soft shoulder (owner, 2026-12-03: the arm separated from the shoulder in a block). Raising an arm swings the collarbone, and the arm's joint
    rides on it, so a housing fixed to the chest is left behind and one fixed to the collarbone tears off the torso. The robot's clavicle-weighted
    housing is blended instead, by distance from the body: the chest where it meets the torso, the collarbone out where it meets the arm, easing
    between (a human shoulder is skinned the same way). Checked with posesim.py."""
    kmax = COLLAR_SHARE if kmax is None else kmax
    coll = {bi["LArm_Collarbone_skin"], bi["RArm_Collarbone_skin"]}
    chest = bi["Chest_skin"]
    out = []
    for p, uv, nm, tn, bt, wts in vertices:
        k = max(0.0, min(1.0, (abs(p[0]) - HOUSING_NEAR) / (HOUSING_FAR - HOUSING_NEAR)))
        k = k * k * (3 - 2 * k) * kmax       # kmax scales the collarbone's share (test frames)
        mixed = {}
        for b, w in wts:
            if b in coll:
                mixed[chest] = mixed.get(chest, 0.0) + w * (1 - k)
                mixed[b] = mixed.get(b, 0.0) + w * k
            else:
                mixed[b] = mixed.get(b, 0.0) + w
        out.append((p, uv, nm, tn, bt, sorted(((b, w) for b, w in mixed.items() if w > 1e-4), key=lambda kv: -kv[1])))
    return out


def main():
    root, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    body_nif = n.Nif(os.path.join(root, "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif"))
    bi = WL.skin_index(body_nif)
    plan = lambda k, mid, tris, pts=None: (place, None)
    left_arm, forearm_info = arm_fit(root, body_nif)
    torso_plan = plan                      # the torso and the chest plates are not narrowed
    right_arm = lambda v: (F.mirror(left_arm(F.mirror(v))[0]), 0)

    def arm_plan_for(f):
        """The housing parts keep the robot's own position (static on the chest bone); every other arm part pivots on the human joint."""
        housing = housing_parts(WL.find(root, f)) if "armleft" in f or "armright" in f else set()
        fit = left_arm if "left" in f else right_arm
        print("  %s: housing parts %s stay in the torso's socket" % (f, sorted(housing)))
        return lambda k, mid, tris, pts=None: ((place if k in housing else fit), None)
    groups = (("AssaultChassisTorso", ["dlc01_torsoassaultron.nif"]), ("AssaultChassisLegs", ["dlc01_legsassaultron.nif"]),
              ("AssaultChassisArms", ["dlc01_armleftassaultron.nif", "dlc01_armrightassaultron.nif"]))
    items = []
    for name, files in groups:
        v, t, sh = WF.build_geometry([(WL.find(root, f), arm_plan_for(f) if "arm" in f else torso_plan if "torso" in f else plan) for f in files], bi)
        if "Arms" in name:
            arms_raw = v
            v = repoint_ball(v, bi)
        before = WF.facing(v, t)
        t, turned = WF.fix_winding(v, t)
        print("  %s: %d vertices, %d triangles; facing %.0f%% before, %.0f%% after turning %d round" % (name, len(v), len(t), 100 * before, 100 * WF.facing(v, t), turned))
        items.append({"kind": "frame", "name": name, "vertices": v, "tris": t, "shader_from": sh})
    v, t, sh = sleeves(body_nif, bi, forearm_info)
    items.append({"kind": "frame", "name": "AssaultChassisSleeves", "vertices": v, "tris": t, "shader_from": sh})
    v, t, sh = collar(body_nif)
    items.append({"kind": "frame", "name": "AssaultChassisCollar", "vertices": v, "tris": t, "shader_from": sh})
    WF.write_piece(body_nif, items, "AssaultChassis", os.path.join(outdir, "AssaultChassis.nif"))
    # temporary test frames for the owner's A/B comparison of the shoulder in third person (2026-12-03): the same model with the housing's collarbone share scaled
    for suffix, kmax in TEST_FRAMES:
        alt = [dict(it) for it in items]
        for it in alt:
            if it["name"] == "AssaultChassisArms":
                it["vertices"] = repoint_ball(arms_raw, bi, kmax)
        WF.write_piece(body_nif, alt, "AssaultChassis" + suffix, os.path.join(outdir, "AssaultChassis%s.nif" % suffix))
    # the base plates: the game's factory armor, made for this body, so the same shift places them
    for name, shapes in PLATES:
        items = []
        for k, files in enumerate(shapes):
            v, t, sh = WF.build_geometry([(WL.find(root, f), arm_plan_for(f) if "armleft" in f or "armright" in f else plan) for f in files], bi)
            if "Arm" in name:
                v = repoint_ball(v, bi)
            t, turned = WF.fix_winding(v, t)
            print("  %s shape %d (%s): %d vertices, %d triangles, turned %d round" % (name, k, "+".join(files), len(v), len(t), turned))
            items.append({"kind": "frame", "name": "%sShape%d" % (name, k), "vertices": v, "tris": t, "shader_from": sh})
        WF.write_piece(body_nif, items, name, os.path.join(outdir, name + ".nif"))


if __name__ == "__main__":
    main()

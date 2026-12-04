#!/usr/bin/env python3
"""Place the Automatron Hydraulic frame parts on the robot body the way the robot workbench does (picture and measurement; standard library).
Each part names the connect point it attaches to (BSConnectPoint::Children); the robot torso and legs list those points (Parents): a parent node, a rotation
quaternion (w, x, y, z), a translation and a scale in that node's own frame. world = node_world * point * part vertex. Then the body's shift (z * 1.015 - 120.6).
  python3 -I hydraplace.py OUT.png
Game-derived output: keep pictures and models out of every repo."""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n  # noqa: E402
import cpoints as C  # noqa: E402

X = os.path.expanduser("~/Games/assault-build/extracted/")
ROBOT = X + "robot/meshes/actors/dlc01/robot/parts/assaultron/"
BASE = X + "stealth-dominator/meshes/actors/dlc01/robot/parts/assaultron/"
ZS, ZT = 1.015, -120.6


def mmul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def mvec(m, v):
    return [sum(m[i][k] * v[k] for k in range(3)) for i in range(3)]


def quat_matrix(q):
    w, x, y, z = q
    return [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]


def node_world(nf, name):
    """(origin, matrix) of a node of a NIF: its local transforms composed up the tree. NIF matrices are stored row by row."""
    par = nf.parents()
    byname = {nf.av_object(i)[0]: i for i in range(len(nf.blocks)) if nf.blocks[i][0] in n.NODES}
    chain, i = [], byname[name]
    while True:
        chain.append(i)
        if i not in par:
            break
        i = par[i]
    o, m = [0.0, 0.0, 0.0], [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    for i in reversed(chain):
        t, r, s = nf.av_object(i)[1]
        lm = [[r[0], r[1], r[2]], [r[3], r[4], r[5]], [r[6], r[7], r[8]]]
        o = [o[k] + mvec(m, [t[0] * 1.0, t[1], t[2]])[k] for k in range(3)]
        m = mmul(m, [[lm[a][b] * s for b in range(3)] for a in range(3)])
    return o, m


def skin_bones(nf):
    """Each skin bone's skin-to-bone transform from the model's skin data: bone-local = s * R * skin + T (R rows)."""
    kinds = [k for k, _, _ in nf.blocks]
    o = nf.blocks[kinds.index("BSSkin::Instance")][1]
    _, data, cnt = struct.unpack_from("<iiI", nf.d, o)
    names = [nf.av_object(r)[0] for r in struct.unpack_from("<%di" % cnt, nf.d, o + 12)]
    p = nf.blocks[data][1] + 4
    out = {}
    for nm in names:
        r = struct.unpack_from("<9f", nf.d, p + 16)
        out[nm] = ([list(r[0:3]), list(r[3:6]), list(r[6:9])], list(struct.unpack_from("<3f", nf.d, p + 52)), struct.unpack_from("<f", nf.d, p + 64)[0])
        p += 68
    return out


def transpose(m):
    return [[m[j][i] for j in range(3)] for i in range(3)]


def point_world(body_nif, point_name, qorder="wxyz"):
    """The connect point in the model's own (skin) space: (origin, matrix). A point on a skin bone is converted straight from that bone's skin data. A
    point on a node that is not a skin bone (the legs' C-BotLegs) is first found in the frame of a skin bone through the rig's node tree: the relative
    transform between two nodes is the same in rig space and in bone space."""
    sb = skin_bones(body_nif)
    for p in C.parents(body_nif):
        if p["name"] != point_name:
            continue
        q = p["rot"] if qorder == "wxyz" else (p["rot"][3], p["rot"][0], p["rot"][1], p["rot"][2])
        pm = [[quat_matrix(q)[a][b] * p["s"] for b in range(3)] for a in range(3)]
        pos, mat = list(p["t"]), pm
        bone = p["parent"]
        if bone not in sb:
            ref = next(b for b in ("Pelvis", "Chest") if b in sb)
            oP, mP = node_world(body_nif, bone)
            oB, mB = node_world(body_nif, ref)
            d = [oP[k] - oB[k] for k in range(3)]
            pos = [sum(mB[i][k] * (d[i] + mvec(mP, p["t"])[i]) for i in range(3)) for k in range(3)]       # M_B^T (o_P - o_B + M_P t)
            mat = mmul(transpose(mB), mmul(mP, pm))
            bone = ref
        R, T, sc = sb[bone]
        Rt = transpose(R)
        world = [sum(Rt[i][k] * (pos[k] - T[k]) for k in range(3)) / sc for i in range(3)]
        return world, [[sum(Rt[i][k] * mat[k][j] for k in range(3)) / sc for j in range(3)] for i in range(3)], p
    raise KeyError(point_name)


def to_assembled(part_nif, base_nifs):
    """Map the part's skin space into the assembled robot space (the space the robot body's own mesh is in) through a bone both are bound to: the part's skin
    -> that bone's frame (its skin data) -> the base's skin space (the base's skin data, inverted). Returns the function, the base used, and how
    far the shared bones disagree with each other (they should not)."""
    sp = skin_bones(part_nif)
    for base in base_nifs:
        sb = skin_bones(base)
        shared = [b for b in sp if b in sb]
        if shared:
            break
    else:
        raise KeyError("no shared bone")

    def through(bone, v):
        R, T, sc = sp[bone]
        xb = [sc * sum(R[i][k] * v[k] for k in range(3)) + T[i] for i in range(3)]
        Rb, Tb, sb_ = sb[bone]
        Rt = transpose(Rb)
        return [sum(Rt[i][k] * (xb[k] - Tb[k]) for k in range(3)) / sb_ for i in range(3)]

    probe = [v for s in part_nif.shapes() for v in s["verts"]][::97][:30]
    spread = 0.0
    if len(shared) > 1:
        spread = max(math.dist(through(shared[0], v), through(b2, v)) for v in probe for b2 in shared[1:])
    return (lambda v: through(shared[0], v)), shared, spread


def placed(part_nif, base_nifs):
    """The part's vertices in body space: through a shared bone into the assembled robot space, then the body's shift."""
    f, shared, spread = to_assembled(part_nif, base_nifs)
    out = []
    for s in part_nif.shapes():
        verts = []
        for v in s["verts"]:
            w = f(v)
            verts.append((w[0], w[1], w[2] * ZS + ZT))
        out.append(dict(s, verts=verts))
    return out, shared, spread


def bases():
    return [n.Nif(BASE + "dlc01_torsoassaultron.nif"), n.Nif(BASE + "dlc01_legsassaultron.nif"), n.Nif(BASE + "dlc01_armleftassaultron.nif"),
            n.Nif(BASE + "dlc01_armrightassaultron.nif")]


def validate():
    """The factory plates land correctly with the plain shift; the shared-bone mapping must agree with it."""
    bs = bases()
    for f in (X + "stealth-dominator/meshes/actors/robot/parts/frontarmorassaultron.nif", X + "stealth-dominator/meshes/actors/robot/parts/reararmorassaultron.nif",
              X + "stealth-dominator/meshes/actors/robot/parts/legleftarmorassaultronupper.nif" if False else X + "stealth-dominator/meshes/actors/robot/parts/armleftassaultronarmor.nif"):
        pn = n.Nif(f)
        shapes, shared, spread = placed(pn, bs)
        a = [v for s in shapes for v in s["verts"]]
        b = [(v[0], v[1], v[2] * ZS + ZT) for s in pn.shapes() for v in s["verts"]]
        print("%-28s shared bones %s spread %.2f: worst vertex difference from the plain shift %.2f" % (os.path.basename(f), shared, spread, max(math.dist(p, r) for p, r in zip(a, b))))


def main():
    if "--validate" in sys.argv:
        return validate()
    bs = bases()
    chassis = os.path.expanduser("~/Games/assault-build/Assault/Meshes/Assault/Armor/AssaultChassis.nif")
    parts = [(10, (s, [tuple(t) for t in s["tris"]])) for s in n.Nif(chassis).shapes() if s["name"] in ("AssaultChassisTorso", "AssaultChassisLegs", "AssaultChassisArms")]
    jobs = (("frontarmor", 1), ("reararmor", 2), ("waistarmor", 5), ("leftlegarmor", 4), ("rightlegarmor", 4), ("armleftarmor", 3), ("armrightarmor", 3),
            ("handleftarmor", 6), ("handrightarmor", 6))
    for nm, col in jobs:
        pf = ROBOT + "assaultronconstruction%s_10.nif" % nm
        if not os.path.exists(pf):
            continue
        try:
            shapes, shared, spread = placed(n.Nif(pf), bs)
        except KeyError:
            print("%-14s: no bone shared with the torso, legs or arms" % nm)
            continue
        allv = [v for s in shapes for v in s["verts"]]
        print("%-14s via %-28s spread %.2f  body-space box x %6.1f..%6.1f  y %6.1f..%6.1f  z %6.1f..%6.1f" % (nm, ",".join(shared), spread, *[f(p[a] for p in allv) for a in range(3) for f in (min, max)]))
        for s in shapes:
            parts.append((col, (s, [tuple(t) for t in s["tris"]])))
    if len(sys.argv) > 1 and not sys.argv[1].startswith("--"):
        n.render(parts, 420, sys.argv[1], cull=True)


if __name__ == "__main__":
    main()

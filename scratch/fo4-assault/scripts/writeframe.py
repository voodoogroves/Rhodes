#!/usr/bin/env python3
"""Write the FO4-Assault frame pieces as worn armor models. Standard library only.

  python3 -I writeframe.py PARTS BODY_CONTAINER HEAD_CONTAINER OUTDIR [--tier 10]

PARTS: the folder holding assaultronconstruction<part>armor_<tier>.nif (from "DLCRobot - Main.ba2",
actors/dlc01/robot/parts/assaultron/). BODY_CONTAINER: the Marine wetsuit's female outfit
(dlc03/armor/combatunderarmor/foutfit.nif, "DLCCoast - Main.ba2"), whose vanilla body shape is
replaced. HEAD_CONTAINER: actors/character/characterassets/basefemalehead.nif.

Each model is the container with its blocks kept byte for byte (the bone nodes, the skin
instance and bone data) except the one shape, its shader and textures, which are ours: the robot
frame's pieces placed on the body (fitlib.py), skinned to the container's own bones by mapping each
robot bone to its human twin, with the robot kit's own material. Writes chest, left and right arm,
left and right leg, head. Output is derived from game files: keep it out of every repo.
"""
import argparse
import math
import os
import struct
import sys

sys.path.insert(0, "/home/deck/Repos/Rhodes/scripts/nif")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nifpreview as n  # noqa: E402
import fitlib as F  # noqa: E402

SKINNED_LAYOUT = 0x0005B00050430208
SKINNED_FLAG = 0x2                      # shader first flag word, offset 16
VERTEX_COLOURS = 0x20                   # shader second flag word, offset 20
ROOT_MATERIAL = 60
TAIL = ["BSSubIndexTriShape", "BSSkin::Instance", "BSSkin::BoneData",
        "BSLightingShaderProperty", "BSShaderTextureSet"]

# robot bone -> the human bone that does the same job (names as the wetsuit's skin lists them)
BONES = {
    "LUpperLegBipedTwist": "LLeg_Thigh_skin", "LLowerLegBiped": "LLeg_Calf_skin",
    "LFootBipedTwist": "LLeg_Foot", "LToeBiped": "LLeg_Toe1",
    "RUpperLegBipedTwist": "RLeg_Thigh_skin", "RLowerLegBiped": "RLeg_Calf_skin",
    "RFootBipedTwist": "RLeg_Foot", "RToeBiped": "RLeg_Toe1",
    "LUpperArmTwist": "LArm_UpperTwist2_skin", "LUpperArmShoulderTwist": "LArm_UpperTwist1_skin",
    "LForearm1": "LArm_ForeArm1_skin", "LClavicleTwist": "LArm_Collarbone_skin",
    "RUpperArmTwist": "RArm_UpperTwist2_skin", "RUpperArmShoulderTwist": "RArm_UpperTwist1_skin",
    "RForearm1": "RArm_ForeArm1_skin", "RClavicleTwist": "RArm_Collarbone_skin",
    "Chest": "Chest_skin", "SPINE1": "Spine1_skin", "SPINE2": "Spine2_skin", "Pelvis": "Pelvis_skin",
    "HeadTwist": "HEAD",
}


def ints(*values):
    return struct.pack("<%di" % len(values), *values)


def header_parts(d):
    def short(p):
        return p + 1 + d[p]
    p = d.index(b"\n") + 1
    p += 9
    count_at = p
    p += 4
    bs = struct.unpack_from("<I", d, p)[0]
    p = short(p + 4)
    if bs > 130:
        p += 4
    p = short(short(p))
    if 103 <= bs < 170:
        p = short(p)
    return d[:count_at], d[count_at + 4:p]


def block_of(nif, i):
    _, offset, size = nif.blocks[i]
    return bytearray(nif.d[offset:offset + size])


def unit(a):
    m = math.sqrt(sum(c * c for c in a))
    return [c / m for c in a] if m > 1e-9 else [1.0, 0.0, 0.0]


def sphere(points):
    c = [(min(p[k] for p in points) + max(p[k] for p in points)) / 2 for k in range(3)]
    return (*c, max(math.dist(p, c) for p in points))


def raw_shape(nif, prefix=None, nth=0):
    """The shape (the first, or the first whose name starts with `prefix`): raw vertex bytes, layout, shader block."""
    for i, (kind, _, _) in enumerate(nif.blocks):
        if kind.endswith("TriShape") and (prefix is None or nif.av_object(i)[0].startswith(prefix)):
            if nth:
                nth -= 1
                continue
            _, _, p = nif.av_object(i)
            skin, shader, alpha = struct.unpack_from("<3i", nif.d, p + 16)
            desc = struct.unpack_from("<Q", nif.d, p + 28)[0]
            count = struct.unpack_from("<H", nif.d, p + 40)[0]
            stride = (desc & 0xF) * 4
            raw = [nif.d[p + 46 + v * stride:p + 46 + (v + 1) * stride] for v in range(count)]
            return {"raw": raw, "stride": stride, "desc": desc, "shader": shader, "skin": skin, "alpha": alpha}
    raise SystemExit("no shape")


def decode(raw, stride):
    """position, uv bytes, normal, tangent, bitangent, [(bone index, weight)] of one raw vertex."""
    pos = struct.unpack_from("<3e", raw, 0)
    sc = lambda b: tuple(x / 127.5 - 1 for x in b)
    bit = (struct.unpack_from("<e", raw, 6)[0], raw[15] / 127.5 - 1, raw[19] / 127.5 - 1)
    w_at = 24 if stride == 36 else 20            # a vertex colour sits before the skin in layout ...9
    weights = struct.unpack_from("<4e", raw, w_at)
    idx = raw[w_at + 8:w_at + 12]
    return pos, raw[8:12], sc(raw[12:15]), sc(raw[16:19]), bit, [(idx[k], weights[k]) for k in range(4) if weights[k] > 0]


def carried(fn, v, normal, tangent, bitangent):
    """Placed position and the directions turned with the placement's slope."""
    point = fn(v)[0]
    cols = F.jacobian(lambda q: fn(q)[0], v)
    across = [F.cross(cols[1], cols[2]), F.cross(cols[2], cols[0]), F.cross(cols[0], cols[1])]
    side = 1 if F.dot(cols[0], across[0]) > 0 else -1
    turn = lambda d: unit([side * sum(across[a][k] * d[a] for a in range(3)) for k in range(3)])
    along = lambda d: unit([sum(cols[a][k] * d[a] for a in range(3)) for k in range(3)])
    return point, turn(normal), along(tangent), along(bitangent)


def build_geometry(sources, skin_index, shape_nth=0, only_nth=False):
    """sources: [(nif path, plan)] where plan(k, mid, tris) -> (fn, drop) or None to leave a part out.
    Returns vertices [(point, uv, normal, tangent, bitangent, [(bone index, weight)])], triangles."""
    vertices, tris_out = [], []
    shader_from = None
    for path, plan in sources:
        nif = n.Nif(path)
        rs = raw_shape(nif, nth=shape_nth)
        bones = list(nif.shapes())[shape_nth]["bones"]
        if shader_from is None:
            shader_from = (nif, rs["shader"])
        everything = n.all_parts(nif)
        if only_nth:                 # one shape of a multi-shape part: its own raw bytes, bones and shader
            one = list(nif.shapes())[shape_nth]
            everything = sorted(((one, tr) for tr in n.loose_parts(one, False)), key=lambda p: len(p[1]), reverse=True)
        for k, (shape, tris) in enumerate(everything, 1):
            pts = [shape["verts"][i] for t in tris for i in t]
            mid = [(max(p[a] for p in pts) + min(p[a] for p in pts)) / 2 for a in range(3)]
            got = plan(k, mid, tris, pts)
            if got is None:
                continue
            fn, drop = got[0], got[1]
            uv_fn = got[2] if len(got) > 2 else None
            used = sorted({i for t in tris for i in t})
            extra = {i: fn(shape["verts"][i])[1] for i in used}
            keep = [t for t in tris if not (drop and drop([extra[i] for i in t]))]
            used = sorted({i for t in keep for i in t})
            levels = got[3] if len(got) > 3 else 0
            local = {}
            raw_verts = []
            for i in used:
                pos, uv, nrm, tan, bit, weights = decode(rs["raw"][i], rs["stride"])
                local[i] = len(raw_verts)
                raw_verts.append((list(shape["verts"][i]), uv, nrm, tan, bit, [(bone, wgt) for bone, wgt in weights]))
            local_tris = [tuple(local[i] for i in t) for t in keep]
            if levels:
                raw_verts, local_tris = subdivide(raw_verts, local_tris, levels)
            base = len(vertices)
            for v, uv, nrm, tan, bit, weights in raw_verts:
                point, nrm, tan, bit = carried(fn, v, nrm, tan, bit)
                if uv_fn:
                    uv = uv_fn(point, uv, v)
                mixed = {}
                for b, w in weights:
                    human = BONES[bones[b]]
                    mixed[skin_index[human]] = mixed.get(skin_index[human], 0) + w
                top = sorted(mixed.items(), key=lambda kv: -kv[1])[:4]
                total = sum(w for _, w in top) or 1
                vertices.append((point, uv, nrm, tan, bit, [(b, w / total) for b, w in top]))
            tris_out += [tuple(base + i for i in t) for t in local_tris]
    return vertices, tris_out, shader_from


def fix_winding(vertices, tris):
    """Turn round every triangle whose winding now disagrees with its own vertex normals. The fit can fold a few triangles (the
    source robot parts have none); the game draws one side of a triangle only, so a folded one is a hole the suit shows through."""
    out, turned = [], 0
    for t in tris:
        a, b, c = (vertices[i][0] for i in t)
        g = F.cross(F.sub(b, a), F.sub(c, a))
        nrm = [sum(vertices[i][2][k] for i in t) for k in range(3)]
        if F.dot(g, nrm) <= 0:
            t = (t[0], t[2], t[1])
            turned += 1
        out.append(t)
    return out, turned


def subdivide(verts, tris, levels):
    """Cut every triangle into four, `levels` times. verts: (position, uv bytes, normal, tangent, bitangent, weights) with the weights
    as (bone, weight) pairs; a new vertex between two takes their average and the first one's weights."""
    verts = list(verts)
    for _ in range(levels):
        mids, new = {}, []

        def mid(a, b):
            key = (min(a, b), max(a, b))
            if key not in mids:
                va, vb = verts[a], verts[b]
                pos = [(va[0][k] + vb[0][k]) / 2 for k in range(3)]
                ua, ub = struct.unpack("<2e", va[1]), struct.unpack("<2e", vb[1])
                uv = struct.pack("<2e", (ua[0] + ub[0]) / 2, (ua[1] + ub[1]) / 2)
                avg = lambda i: unit([(va[i][k] + vb[i][k]) / 2 for k in range(3)])
                verts.append((pos, uv, avg(2), avg(3), avg(4), va[5]))
                mids[key] = len(verts) - 1
            return mids[key]
        for a, b, c in tris:
            ab, bc, ca = mid(a, b), mid(b, c), mid(c, a)
            new += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        tris = new
    return verts, tris


def back_strap(body, side, bone, yellow_spot, per_unit, z_c, a0_deg, a1_deg):
    """A simple worn strap across the back of the leg, from the outer side plate round to the inner one (owner: "just something to join
    across the back", then "up by the lower thigh, above the knee"). Built in the left leg's space as a swept strip (outer face, inner
    face, top, bottom, two end caps) round the leg's ellipse at the strap's height, standing off the suit's real back surface; mirrored for
    the right leg. Textured from the robot kit's worn yellow panel. Returns vertices and triangles."""
    Z_C, H, T = z_c, 3.0, 0.7                      # height of its middle, its height, its thickness
    A0, A1, N = a0_deg, a1_deg, 16                 # sweep round the back, from inside the outer plate to inside the inner one
    CLEAR_IN = 0.9                                 # standoff from the leg
    cx, cy, rx, ry = body.leg_slice(Z_C)

    def surface(a):
        return 1.0 / math.sqrt((math.cos(a) / rx) ** 2 + (math.sin(a) / ry) ** 2)
    angles = [math.radians(A0 + (A1 - A0) * i / N) for i in range(N + 1)]
    ring = []                                      # (angle, inner radius, outer radius, arc length)
    arc = 0.0
    prev = None
    for a in angles:
        r_in = surface(a) + CLEAR_IN
        for _ in range(20):                        # never inside the suit's real back surface
            x, y = cx + r_in * math.cos(a), cy + r_in * math.sin(a)
            ys = [body.rear_y(x, z) for z in (Z_C - H / 2, Z_C, Z_C + H / 2)]
            if all(s is None or y < s - 0.3 for s in ys) or math.sin(a) >= 0:
                break
            r_in += 0.2
        p = (cx + r_in * math.cos(a), cy + r_in * math.sin(a))
        if prev is not None:
            arc += math.dist(p, prev)
        prev = p
        ring.append((a, r_in, r_in + T, arc))
    mirror = side == "right"
    sx = -1.0 if mirror else 1.0
    verts, tris = [], []
    weights = [(bone, 1.0)]

    def uv(s, z):
        return struct.pack("<2e", yellow_spot[0] + per_unit * s, yellow_spot[1] + per_unit * (Z_C - z))

    def add(points, normal, tangent, bitangent, s_z):
        """A quad of four (point, arc length, z) with one normal, in order around it; two triangles facing along the normal."""
        base = len(verts)
        for (p, s, z) in points:
            verts.append(([sx * p[0], p[1], p[2]], uv(s, z), unit([sx * normal[0], normal[1], normal[2]]),
                          unit([sx * tangent[0], tangent[1], tangent[2]]), unit([sx * bitangent[0], bitangent[1], bitangent[2]]), weights))
        a_, b_, c_, d_ = (verts[base + k][0] for k in range(4))
        g = F.cross(F.sub(b_, a_), F.sub(c_, a_))
        want = [sx * normal[0], normal[1], normal[2]]
        order = [(0, 1, 2), (0, 2, 3)] if F.dot(g, want) > 0 else [(0, 2, 1), (0, 3, 2)]
        for t in order:
            tris.append(tuple(base + i for i in t))

    z0, z1 = Z_C - H / 2, Z_C + H / 2
    pt = lambda a, r, z: (cx + r * math.cos(a), cy + r * math.sin(a), z)
    for (a, ri, ro, s), (a2, ri2, ro2, s2) in zip(ring[:-1], ring[1:]):
        am = (a + a2) / 2
        radial = (math.cos(am), math.sin(am), 0.0)
        tan = (-math.sin(am), math.cos(am), 0.0)
        up = (0.0, 0.0, 1.0)
        add([(pt(a, ro, z0), s, z0), (pt(a2, ro2, z0), s2, z0), (pt(a2, ro2, z1), s2, z1), (pt(a, ro, z1), s, z1)], radial, tan, (0, 0, -1), 0)       # outer face
        add([(pt(a, ri, z0), s, z0), (pt(a2, ri2, z0), s2, z0), (pt(a2, ri2, z1), s2, z1), (pt(a, ri, z1), s, z1)], (-radial[0], -radial[1], 0.0), tan, (0, 0, -1), 0)   # inner face
        add([(pt(a, ri, z1), s, z1), (pt(a2, ri2, z1), s2, z1), (pt(a2, ro2, z1), s2, z1), (pt(a, ro, z1), s, z1)], up, tan, radial, 0)                 # top
        add([(pt(a, ri, z0), s, z0), (pt(a2, ri2, z0), s2, z0), (pt(a2, ro2, z0), s2, z0), (pt(a, ro, z0), s, z0)], (0, 0, -1), tan, radial, 0)         # bottom
    for (a, ri, ro, s), sign in ((ring[0], -1.0), (ring[-1], 1.0)):                                                                                     # end caps
        tan = (-math.sin(a), math.cos(a), 0.0)
        add([(pt(a, ri, z0), s, z0), (pt(a, ro, z0), s, z0), (pt(a, ro, z1), s, z1), (pt(a, ri, z1), s, z1)], (sign * tan[0], sign * tan[1], 0.0), (math.cos(a), math.sin(a), 0.0), (0, 0, -1), 0)
    if mirror:
        tris = [(t[0], t[2], t[1]) for t in tris]        # mirrored: the winding turns round with it
    return verts, tris


def components(tris):
    """Loose parts of a triangle list: lists of triangle numbers (parts share no vertex)."""
    parent = {}

    def find(a):
        parent.setdefault(a, a)
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    for t in tris:
        for i in t[1:]:
            parent[find(i)] = find(t[0])
    groups = {}
    for n_, t in enumerate(tris):
        groups.setdefault(find(t[0]), []).append(n_)
    return list(groups.values())


def clear_outer_leg(vertices, tris, side):
    """Outside of a leg, in the left leg's terms (outer is -x; the right leg is mirrored in and back out):
    1. the swivel plate at the knee (33 triangles, 2 units across) stands 1.4 further out, so it is not sunk in the side plate;
    2. the small decal triangles (bolts, vents; 1 or 2 triangles) that sit on a part are raised onto its outer surface,
       so they stop clipping through it (the black diamond on the outer plate: black decals buried in a bracket)."""
    flip = -1.0 if side == "right" else 1.0
    pts = [[flip * c if a == 0 else c for a, c in enumerate(v[0])] for v in vertices]       # left-leg space
    parts = components(tris)
    box = {}
    for n_, g in enumerate(parts):
        used = sorted({i for t in g for i in tris[t] for i in [i]})
        box[n_] = (used, [(min(pts[i][a] for i in used), max(pts[i][a] for i in used)) for a in range(3)])
    swivels = [n_ for n_, g in enumerate(parts) if 30 <= len(g) <= 36 and -16.5 < box[n_][1][0][0] and box[n_][1][0][1] < -12.5
               and -87 < box[n_][1][2][0] and box[n_][1][2][1] < -79]
    for n_ in swivels:
        old = [list(pts[i]) for i in box[n_][0]]
        for i in box[n_][0]:
            pts[i][0] -= 1.4
        # what it was fixed to (the knee plate's outer end, the small bracket behind it) comes out with it, with a falloff, so the swivel
        # still touches them: every vertex of another small part within REACH of where the swivel was moves out by 1.4 x (1 - distance / REACH)
        REACH = 1.5
        moved = set(box[n_][0])
        for m_, g in enumerate(parts):
            if m_ == n_ or len(g) > 150:
                continue                        # not the side plate (it stays on the suit) or the big parts
            for i in box[m_][0]:
                if i in moved:
                    continue
                d = min(math.dist(pts[i], o) for o in old)
                if d < REACH:
                    pts[i][0] -= 1.4 * (1.0 - d / REACH)
                    moved.add(i)
    # surfaces for the decals: every other part with 4 or more triangles, outermost x at (y, z)
    hosts = [(n_, g) for n_, g in enumerate(parts) if len(g) >= 4]

    def outer_x(y, z, skip):
        best = None
        for n_, g in hosts:
            if n_ == skip:
                continue
            for t in g:
                a, b, c = (pts[i] for i in tris[t])
                d = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2])
                if abs(d) < 1e-9:
                    continue
                u = ((y - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (z - a[2])) / d
                v = ((b[1] - a[1]) * (z - a[2]) - (y - a[1]) * (b[2] - a[2])) / d
                if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                    x = a[0] + u * (b[0] - a[0]) + v * (c[0] - a[0])
                    if best is None or x < best:
                        best = x
        return best
    lifted = 0
    for n_, g in enumerate(parts):
        if len(g) > 2 or box[n_][1][0][1] > -11.0:
            continue                            # only decals on the outer side
        for i in box[n_][0]:
            x = outer_x(pts[i][1], pts[i][2], n_)
            if x is not None and pts[i][0] > x - 0.12 and pts[i][0] < x + 2.5:
                pts[i][0] = x - 0.12
                lifted += 1
    out = []
    for v, p in zip(vertices, pts):
        q = tuple(flip * c if a == 0 else c for a, c in enumerate(p))
        out.append((q,) + tuple(v[1:]))
    return out, len(swivels), lifted


def pack_vertex(v):
    point, uv, normal, tangent, bit, weights = v
    packed = lambda xs: bytes(max(0, min(255, round((x + 1) * 127.5))) for x in xs)
    w = [x for _, x in weights] + [0.0] * (4 - len(weights))
    b = [i for i, _ in weights] + [0] * (4 - len(weights))
    return (struct.pack("<4e", *point, bit[0]) + uv + packed(normal) + packed(bit[1:2]) + packed(tangent)
            + packed(bit[2:3]) + struct.pack("<4e4B", *w, *b))


def shape_bytes(name, flags, centre, skin, shader, desc, nt, nv, body, faces, alpha=-1):
    segments = struct.pack("<3I", nt, 3, 3) + b"".join(
        struct.pack("<IIiI", 0, nt if k == 2 else 0, -1, 0) for k in range(3))
    head = struct.pack("<iIiI13fi", name, 0, -1, flags, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1, -1)
    return (head + struct.pack("<4f3iQIHI", *centre, skin, shader, alpha, desc, nt, nv, len(body) + len(faces))
            + body + faces + segments)


def plate_item(path, rule, material, nodes, fit=None, prefix="F_"):
    """A vanilla combat armor shape cut down to the loose parts `rule` keeps. Its vertex bytes are the
    vanilla ones (weights and bone numbers stay), so it is skinned as the vanilla piece is, with a skin
    instance of its own pointing at the container's bone nodes by name."""
    nif = n.Nif(path)
    rs = raw_shape(nif, prefix)
    shape0 = next(sh for sh in nif.shapes() if sh["name"].startswith(prefix))
    info = []
    for k, (shape, tris) in enumerate(n.all_parts(nif), 1):
        if shape["name"] != shape0["name"]:
            continue
        pts = [shape["verts"][i] for t in tris for i in t]
        box = [(min(p[a] for p in pts), max(p[a] for p in pts)) for a in range(3)]
        info.append({"k": k, "tris": tris, "box": box})
    keep = rule(info)
    tris = [t for p in info if p["k"] in keep for t in p["tris"]]
    used = sorted({i for t in tris for i in t})
    new = {old: i for i, old in enumerate(used)}
    kinds = [k for k, _, _ in nif.blocks]
    si = rs["skin"]              # this shape's own skin instance (the torso model has a decal's first)
    o = nif.blocks[si][1]
    _, data_ref, count = struct.unpack_from("<iiI", nif.d, o)
    names = [nif.av_object(r)[0] for r in struct.unpack_from("<%di" % count, nif.d, o + 12)]
    # a helper bone the container lacks follows its twin (name with or without "_skin"), which sits in the same place
    stand_in = {}
    for nm in names:
        if nm not in nodes:
            twin = nm[:-5] if nm.endswith("_skin") else nm + "_skin"
            if twin not in nodes:
                raise SystemExit("bone %s of %s has no stand-in in the container" % (nm, path))
            stand_in[nm] = twin
    if stand_in:
        print("  bones standing in:", ", ".join("%s -> %s" % kv for kv in stand_in.items()))
    names = [stand_in.get(nm, nm) for nm in names]
    if fit:
        # move the plate: positions through fit(points)(p), directions turned with the slope, same weights and bones
        if rs["stride"] != 32:
            raise SystemExit("a moved plate needs the 32 byte skinned layout")
        fn = fit([decode(rs["raw"][i], 32)[0] for i in used])
        moved = []
        for i in used:
            pos, uv, nrm, tan, bit, weights = decode(rs["raw"][i], 32)
            point, nrm, tan, bit = carried(lambda v: (fn(v), 0), list(pos), nrm, tan, bit)
            moved.append((point, uv, nrm, tan, bit, weights))
        body, points = b"".join(pack_vertex(v) for v in moved), [v[0] for v in moved]
    else:
        body = b"".join(rs["raw"][i] for i in used)
        points = [struct.unpack_from("<3e", rs["raw"][i], 0) for i in used]
    return {"kind": "plate", "name": material[1], "desc": rs["desc"],
            "body": body, "count": len(used),
            "tris": [tuple(new[i] for i in t) for t in tris],
            "points": points,
            "bones": [nodes[nm] for nm in names], "bonedata": block_of(nif, data_ref),
            "nif": nif, "shader": rs["shader"], "material": material[0], "kept": len(keep), "of": len(info)}


def effect_blocks(container, first, item, base, string, flags):
    """The blocks of an animated effect shape (Voltaic's electric glow): the shape, a skin instance (the container's: its bones), then the source part's own effect shader, its
    controller chain (UV scrolls), their interpolators and data, and the alpha property, copied as they are with every reference renumbered to start at `base`.
    Returns (blocks, kinds)."""
    src, sidx, aidx = item["src"], item["shader"], item["alpha"]
    shader = bytearray(block_of(src, sidx))
    ctrls, c = [], struct.unpack_from("<i", shader, 8)[0]                  # the shader's first controller; each controller names the next
    while c >= 0:
        ctrls.append(c)
        c = struct.unpack_from("<i", block_of(src, c), 0)[0]
    interps = [struct.unpack_from("<i", block_of(src, c), 26)[0] for c in ctrls]
    datas = [struct.unpack_from("<i", block_of(src, i), 4)[0] for i in interps]
    nc = len(ctrls)
    at_shader, at_ctrl, at_int, at_data, at_alpha = base + 2, base + 3, base + 3 + nc, base + 3 + 2 * nc, base + 3 + 3 * nc
    vertices, tris = item["vertices"], item["tris"]
    body = b"".join(pack_vertex(v) for v in vertices)
    faces = b"".join(struct.pack("<3H", *t) for t in tris)
    out = [shape_bytes(string(item["name"]), flags, sphere([v[0] for v in vertices]), base + 1, at_shader, SKINNED_LAYOUT, len(tris), len(vertices), body, faces, alpha=at_alpha),
           bytes(block_of(container, first + 1))]
    name = struct.unpack_from("<i", shader, 0)[0]
    if name >= 0:
        struct.pack_into("<i", shader, 0, string(src.string(name)))
    struct.pack_into("<i", shader, 8, at_ctrl if nc else -1)
    out.append(bytes(shader))
    for k, c in enumerate(ctrls):
        b = bytearray(block_of(src, c))
        struct.pack_into("<i", b, 0, at_ctrl + k + 1 if k + 1 < nc else -1)
        struct.pack_into("<i", b, 22, at_shader)
        struct.pack_into("<i", b, 26, at_int + k)
        out.append(bytes(b))
    for k, i in enumerate(interps):
        b = bytearray(block_of(src, i))
        struct.pack_into("<i", b, 4, at_data + k)
        out.append(bytes(b))
    out += [bytes(block_of(src, d)) for d in datas]
    alpha = bytearray(block_of(src, aidx))
    name = struct.unpack_from("<i", alpha, 0)[0]
    if name >= 0:
        struct.pack_into("<i", alpha, 0, string(src.string(name)))
    out.append(bytes(alpha))
    kinds = ["BSSubIndexTriShape", "BSSkin::Instance", src.blocks[sidx][0]] + [src.blocks[c][0] for c in ctrls] + [src.blocks[i][0] for i in interps] \
        + [src.blocks[d][0] for d in datas] + [src.blocks[aidx][0]]
    return out, kinds


def write_piece(container, items, label, out):
    """items: the frame item (dict kind 'frame': vertices, tris, shader_from) then plate items."""
    kinds = [k for k, _, _ in container.blocks]
    first = len(kinds) - len(TAIL)
    if kinds[first:] != TAIL:
        raise SystemExit("unexpected container blocks: %s" % kinds[first:])
    strings = list(container.strings)

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)

    flags = struct.unpack_from("<I", block_of(container, first), 12)[0]
    blocks = [bytes(block_of(container, i)) for i in range(first)]
    kinds_out = list(kinds[:first])
    summary = []
    roots = []                                   # each item's shape block, for the root's children (an effect item has more blocks than the usual five)
    for n_item, item in enumerate(items):
        base = len(blocks)
        roots.append(base)
        if item["kind"] == "effect":
            if n_item == 0:
                raise SystemExit("the first item must be the frame: the effect's skin points at its bone data")
            eb, ek = effect_blocks(container, first, item, base, string, flags)
            blocks += eb
            kinds_out += ek
            summary.append((item["name"], len(item["vertices"]), len(item["tris"]), "effect shader"))
            continue
        if item["kind"] == "frame":
            src, shader_at = item["shader_from"]
            shader = block_of(src, shader_at)
            material = item.get("material") or src.string(struct.unpack_from("<i", shader, 4)[0])
            skinned, no_colour = True, True
            vertices, tris = item["vertices"], item["tris"]
            body = b"".join(pack_vertex(v) for v in vertices)
            desc, nv = SKINNED_LAYOUT, len(vertices)
            centre = sphere([v[0] for v in vertices])
            skin = bytes(block_of(container, first + 1))
            bonedata = bytes(block_of(container, first + 2))
            name = item["name"]
        else:
            src, shader_at = item["nif"], item["shader"]
            shader = block_of(src, shader_at)
            material = item["material"]
            skinned, no_colour = True, item.get("no_colour", False)
            tris, body, desc, nv = item["tris"], item["body"], item["desc"], item["count"]
            centre = sphere(item["points"])
            skin = ints(0, base + 2) + struct.pack("<I", len(item["bones"])) + ints(*item["bones"]) + struct.pack("<I", 0)
            bonedata = bytes(item["bonedata"])
            name = item["name"]
        textures = struct.unpack_from("<i", shader, 40)[0]
        template = struct.unpack_from("<i", shader, ROOT_MATERIAL)[0]
        template = src.string(template) if template >= 0 else None
        struct.pack_into("<i", shader, 4, string(material))
        struct.pack_into("<i", shader, ROOT_MATERIAL, -1 if template is None else string(template))
        if skinned:
            struct.pack_into("<I", shader, 16, struct.unpack_from("<I", shader, 16)[0] | SKINNED_FLAG)
        if no_colour:
            struct.pack_into("<I", shader, 20, struct.unpack_from("<I", shader, 20)[0] & ~VERTEX_COLOURS)
        struct.pack_into("<i", shader, 40, base + 4)
        faces = b"".join(struct.pack("<3H", *t) for t in tris)
        blocks += [shape_bytes(string(name), flags, centre, base + 1, base + 3, desc, len(tris), nv, body, faces),
                   skin, bonedata, bytes(shader), bytes(block_of(src, textures))]
        kinds_out += TAIL
        summary.append((name, nv, len(tris), material))
    # the container's root keeps its own shape (item 0); add the others to its children
    if len(items) > 1:
        root = bytearray(blocks[0])
        count = struct.unpack_from("<I", root, 72)[0]
        if len(root) != 76 + 4 * count:
            raise SystemExit("unexpected root node layout")
        struct.pack_into("<I", root, 72, count + len(items) - 1)
        root += ints(*roots[1:])
        blocks[0] = bytes(root)

    before, after = header_parts(container.d)
    types = list(dict.fromkeys(kinds_out))
    data = bytearray(before + struct.pack("<I", len(blocks)) + after)
    data += struct.pack("<H", len(types))
    for t in types:
        data += struct.pack("<I", len(t)) + t.encode()
    data += struct.pack("<%dH" % len(kinds_out), *(types.index(t) for t in kinds_out))
    data += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    data += struct.pack("<II", len(strings), max(len(s) for s in strings))
    for s in strings:
        data += struct.pack("<I", len(s)) + s.encode("latin1")
    data += struct.pack("<I", 0)
    for b in blocks:
        data += b
    data += ints(1, 0)
    with open(out, "wb") as f:
        f.write(data)
    # read back
    check = n.Nif(out)
    sh = list(check.shapes())
    if len(sh) != len(items):
        raise SystemExit("FAIL: %s has %d shapes, expected %d" % (out, len(sh), len(items)))
    for s_read, (name, nv, nt, material) in zip(sh, summary):
        if len(s_read["tris"]) != nt or len(s_read["verts"]) != nv:
            raise SystemExit("FAIL: %s shape %s does not read back as written" % (out, name))
    for i, (kind, offset, _) in enumerate(check.blocks):
        if kind == "BSLightingShaderProperty":
            refs = [struct.unpack_from("<i", check.d, offset + at)[0] for at in (4, ROOT_MATERIAL)]
            if any(not -1 <= r < len(check.strings) for r in refs):
                raise SystemExit("FAIL: shader string reference outside the table: %s" % refs)
    for s_read, (name, nv, nt, material) in zip(sh, summary):
        top = max((b for w in s_read["weights"] for b, _ in w), default=-1)
        if top >= len(s_read["bones"]):
            raise SystemExit("FAIL: %s shape %s uses bone %d but lists only %d" % (out, name, top, len(s_read["bones"])))
    for k, (name, nv, nt, material) in enumerate(summary):
        pts = sh[k]["verts"]
        print("%-24s %-26s %5d vertices %5d triangles  %s" % (os.path.basename(out) if k == 0 else "", name, nv, nt, material))


def facing(vertices, tris):
    ok = 0
    for t in tris:
        a, b, c = (vertices[i][0] for i in t)
        g = F.cross(F.sub(b, a), F.sub(c, a))
        nrm = [sum(vertices[i][2][k] for i in t) for k in range(3)]
        ok += F.dot(g, nrm) > 0
    return ok / max(1, len(tris))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("parts"); ap.add_argument("body"); ap.add_argument("head"); ap.add_argument("outdir"); ap.add_argument("combat", help="folder holding the combat armor models")
    ap.add_argument("--tier", default="10")
    ap.add_argument("--clear", type=float, default=0.8)
    ap.add_argument("--leg-clear", type=float, default=1.2, help="standoff of the leg hardware from the leg (0.8 before)")
    ap.add_argument("--no-outer-fix", action="store_true", help="for fault finding: skip the swivel move and the decal lift")
    ap.add_argument("--no-winding", action="store_true", help="for fault finding: leave folded triangles as they are")
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    part = lambda name: os.path.join(args.parts, "assaultronconstruction%sarmor_%s.nif" % (name, args.tier))
    body_nif = n.Nif(args.body)
    suit_tris = [tuple(s["verts"][i] for i in t) for s in body_nif.shapes() for t in s["tris"]]
    body = F.Body([v for s in body_nif.shapes() for v in s["verts"]], args.clear, suit_tris)
    body.leg_clear = args.leg_clear

    def skin_index(nif):
        si = [k for k, _, _ in nif.blocks].index("BSSkin::Instance")
        o = nif.blocks[si][1]
        _, _, cnt = struct.unpack_from("<iiI", nif.d, o)
        refs = struct.unpack_from("<%di" % cnt, nif.d, o + 12)
        return {nif.av_object(r)[0]: i for i, r in enumerate(refs)}

    bi = skin_index(body_nif)

    def leg(side):
        m = F.mirror if side == "right" else (lambda v: list(v))

        def plan(k, mid, tris, pts=None):
            ext = [max(p[a] for p in pts) - min(p[a] for p in pts) for a in range(3)]
            if ext[0] < 1.5 and 12.0 < ext[1] < 14.0 and 26.0 < ext[2] < 28.0 and abs(mid[0]) > 10.0:
                # The raised outer side plate: a flat polygon with few corners, so its middle cut through the thigh's bulge (the black
                # diamond; owner: "peek through on the side of the leg"). Cut it finer, and keep every point, on both faces together,
                # off the suit's true outer surface.
                def fn(v):
                    vl = m(list(v))
                    p = body.leg(vl)
                    inner = p[0] + 0.8 * (-11.6 - vl[0])           # the face nearest the leg (robot x -11.6); the plate is 1.0 thick
                    sx = body.outer_x(p[1], p[2])
                    p[0] -= max(0.0, inner - (sx - F.SUIT_CLEAR)) if sx is not None else 0.0
                    return (m(p), 0)
                return fn, None, None, 3
            return (lambda v: (m(body.leg(m(v))), 0)), None
        return plan

    def arm(side):
        m = F.mirror if side == "right" else (lambda v: list(v))
        def fn(v):
            p, t = body.arm(m(v))
            return m(p), t
        drop = (lambda ts: sum(ts) / len(ts) > 0.5) if side == "left" else None     # Pip-Boy side
        return lambda k, mid, tris, pts=None: (fn, drop)

    chest = lambda spec: (lambda k, mid, tris, pts=None: ((lambda v: (body.chest(v, *spec), 0)), None))

    def front(k, mid, tris, pts=None):
        if k in F.RING_HEIGHTS:         # the two tilted rings: dropped (owner, 2026-12-02: "let's just drop them")
            return None                 # (F.ring_fn can still level them into a belt)
        return chest(F.FRONT)(k, mid, tris, pts)

    def head(k, mid, tris, pts=None):
        if k == F.PLATE_PART:           # the solid front plate: dropped
            return None
        f = F.head_part(k, mid)
        return (lambda v: (f(v), 0)), None

    out_dir = args.outdir
    nodes = {body_nif.av_object(i)[0]: i for i, (k, _, _) in enumerate(body_nif.blocks) if k == "NiNode"}
    coa = args.combat

    def mat(name):
        return ("Materials\\Assault\\%s.BGSM" % name, name)

    everything = lambda info: {p["k"] for p in info}
    above = lambda z: (lambda info: {p["k"] for p in info if (p["box"][2][0] + p["box"][2][1]) / 2 >= z})

    def thigh(info):
        top = [p for p in info if (p["box"][2][0] + p["box"][2][1]) / 2 > -72]
        return {max(top, key=lambda p: len(p["tris"]))["k"]}

    # the vanilla belt (part 6) and the three pouches on the wearer's right hip (parts 11, 12, 13), with the vest
    # Belt set (vanilla torso part numbers, measured): the belt 6 and its buckles 8, 41, 48, 56, 57, small plates 40, 32, 33 and back loops
    # 29, 30, 44, 45; the three pouches on the right hip 11, 12, 13; the four small pouches on the left hip 36, 37, 38, 39; the back pouch 3.
    BELT = (3, 6, 8, 11, 12, 13, 29, 30, 32, 33, 36, 37, 38, 39, 40, 41, 44, 45, 48, 56, 57,
            7, 18, 23, 26, 27, 46, 47)       # the last row: the groin plate and its hanging straps and buckles (owner: something below the belt)
    with_belt = lambda info: above(-34)(info) | {p["k"] for p in info if p["k"] in BELT}
    # the vest fabric (parts 1 and 2, the garment itself) stays graphite; the straps, belt, buckles and plates are metal yellow
    vest = lambda info: {p["k"] for p in info if p["k"] in (1, 2)}
    POUCHES = (3, 11, 12, 13, 36, 37, 38, 39, 40, 41, 48)      # the pouches, the canteen and its cap (41) and bracket (48): black fabric, the game's own snaps and caps
    pouches = lambda info: with_belt(info) & set(POUCHES)
    metal = lambda info: with_belt(info) - {1, 2} - set(POUCHES)
    frame_points = {}          # each piece's frame vertices, for fits that must keep clear of them

    def channel(name, lo=-78.0, hi=-56.0):
        """The middle of the widest empty arc on the front half of the leg's thigh, in degrees about the leg's axis
        (0 inner, 90 front, 180 outer): where the frame's hardware leaves a channel."""
        bins = [0] * 72
        for p in frame_points[name]:
            if lo <= p[2] <= hi:
                cx, cy = body.leg_slice(p[2])[:2]
                bins[int((math.degrees(math.atan2(p[1] - cy, p[0] - cx)) % 360) // 5)] += 1
        best, run = (0, 90.0), 0
        for i in range(4, 33):                      # 20 to 165 degrees
            run = run + 1 if bins[i] <= 1 else 0
            if run > best[0]:
                best = (run, (i - run / 2.0 + 0.5) * 5.0)
        print("  %s: channel at %.0f degrees (%d degrees wide)" % (name, best[1], best[0] * 5))
        return best[1]

    def thigh_front(points):
        """The left thigh plate, smaller, centred on the frame's channel, and shrink-wrapped onto the leg: its distance from
        the leg's surface (not from the axis) is kept to TIGHT plus a flattened share of its own relief, so it follows the leg's
        shape and sits just off it, whatever angle it is turned to."""
        sa, sh = 0.70, 0.85                  # angular span, height
        TIGHT, FLAT = 0.9, 0.15              # standoff from the leg, and how much of the plate's own relief stays (flatter: was 0.45)
        CURVE = 0.30                         # how much of the way from the leg's curve to a flat plate its width goes
        ROLL = math.radians(6.0)             # turned clockwise as seen from the front (the top toward the wearer's left); owner: "a slight bit"
        cache = {}

        def ell(z):
            key = round(z * 4)
            if key not in cache:
                cache[key] = body.leg_slice(z)
            return cache[key]

        def surface(a, z):
            _, _, rx, ry = ell(z)
            return 1.0 / math.sqrt((math.cos(a) / rx) ** 2 + (math.sin(a) / ry) ** 2)

        def polar(p):
            cx, cy = ell(p[2])[:2]
            return math.atan2(p[1] - cy, p[0] - cx), math.hypot(p[0] - cx, p[1] - cy)

        gaps = sorted(polar(p)[1] - surface(polar(p)[0], p[2]) for p in points)
        gmin = gaps[len(gaps) // 20]
        angles = [polar(p)[0] for p in points]
        mean = math.atan2(sum(math.sin(a) for a in angles), sum(math.cos(a) for a in angles))
        turn = math.radians(channel("AssaultFrameLeftLeg")) - mean       # the plate's middle onto the channel
        zc = (min(p[2] for p in points) + max(p[2] for p in points)) / 2
        print("  left thigh plate: standoff from the leg %.1f to %.1f before, about %.1f to %.1f after" % (
            gaps[0], gaps[-1], TIGHT, TIGHT + FLAT * (gaps[-1] - gmin)))

        centre = mean + turn
        rm = surface(centre, zc)                  # the leg's radius where the plate's middle sits

        def fn(p):
            a, r = polar(p)
            g = r - surface(a, p[2])
            d = math.atan2(math.sin(a - mean), math.cos(a - mean))
            s, h = d * rm, p[2] - zc                  # the plate as a flat sheet: across, and up
            s, h = s * math.cos(ROLL) + h * math.sin(ROLL), -s * math.sin(ROLL) + h * math.cos(ROLL)
            a2 = centre + (s / rm) * sa
            z2 = zc + h * sh
            cx, cy = ell(z2)[:2]
            on_leg = surface(a2, z2)
            away = min(abs(a2 - centre), 1.2)
            flat = max(0.0, rm / math.cos(away) - on_leg) * CURVE     # a flat plate would stand this far off the curved leg
            r2 = on_leg + TIGHT + max(0.0, g - gmin) * FLAT + flat
            return [cx + r2 * math.cos(a2), cy + r2 * math.sin(a2), z2]
        return fn

    plates = {
        "AssaultFrameChest": [("f_torso_mid", vest, "CombatShadow_Torso"), ("f_torso_mid", metal, "CombatMetal_Torso"),
                              ("f_torso_mid", pouches, "CombatPouch_Torso")],
        "AssaultFrameLeftArm": [("f_arm_mid_l", everything, "CombatShadow_Arm")],
        "AssaultFrameRightArm": [("f_arm_r", everything, "CombatShadow_Arm")],
        # The combat thigh plates are off (owner, 2026-12-02): `("f_leg_mid_l", thigh, "CombatShadow_Leg", thigh_front)` brings the
        # tight left one back, `("f_leg_mid_r", thigh, "CombatShadow_Leg")` the plain right one.
    }
    def panel(side):
        """The Actuated frame's flat outer thigh panel (a 1 unit sheet, 13 x 23) laid on the front of the thigh, on the frame's
        channel: bent round the leg, standing a little off it, in the frame's own robot-kit yellow. Left leg's file for the
        left, right leg's for the right (mirror of the same placement)."""
        m = F.mirror if side == "right" else (lambda v: list(v))
        SW, SH, TIGHT, ZC = 0.75, 0.95, 0.9, -67.0        # across, up, standoff, height of the panel's middle
        cache = {}

        def leg_at(z):
            key = round(z * 4)
            if key not in cache:
                cache[key] = body.leg_slice(z)
            return cache[key]

        def surface(a, z):
            _, _, rx, ry = leg_at(z)
            return 1.0 / math.sqrt((math.cos(a) / rx) ** 2 + (math.sin(a) / ry) ** 2)

        def plan(k, mid, tris, pts=None):
            ext = [max(p[a] for p in pts) - min(p[a] for p in pts) for a in range(3)]
            if not (ext[0] < 2.0 and 12.0 < ext[1] < 15.0 and ext[2] > 21.0 and abs(mid[0]) > 8.0):
                return None                    # only the outer thigh panel
            centre = math.radians(channel("AssaultFrameLeftLeg"))
            xm = mid[0] if side == "left" else -mid[0]
            rm = surface(centre, ZC)

            def left_space(v):
                x, y, z = v
                a = centre + (y - mid[1]) * SW / rm
                z2 = ZC + (z - mid[2]) * SH
                cx, cy = leg_at(z2)[:2]
                r = surface(a, z2) + TIGHT + 0.5 - (x - xm)      # the outer face (more negative x) stands furthest out
                return [cx + r * math.cos(a), cy + r * math.sin(a), z2]
            return (lambda v: (m(left_space(m(v))), 0)), None
        return plan

    leg_file = lambda side: os.path.join(args.parts, "assaultronconstruction%sarmor_01.nif" % (side + "leg"))

    def front_copy(side):
        """A second front plate on the thigh: a copy of the frame's own flat front plate (8.5 wide, 12.5 tall, under 1 thick, between
        the two raised side plates), raised so its bottom overlaps the original's top and its top reaches the middle of the hip wheel
        (owner: "stop the top at the centre of the side wheel"). Welded to the side plates (owner: "make it follow that side piece like
        it is welded"): at every height its two edges lie on the inner faces of the raised side plates, placed by the same fit as
        the side plates themselves, and its front face is flush with their front edges, on the leg's curve, never inside the leg."""
        m = F.mirror if side == "right" else (lambda v: list(v))
        WHEEL_Z, NEW_H = 65.2, 14.5          # robot height of the hip wheel's middle (part 1: 57.5 to 72.9); the copy's height
        XO, XI, YF, Y0, THICK = -11.6, -3.4, 7.2, 5.8, 0.9    # the side plates' inner faces and front edge, and the front plate's own back and thickness
        # The outer edge widens by this (robot units, negative = inward) between the wheel's bottom and its middle, so the plate's top outer
        # corner reaches the wheel's inner face. Tried: +3.5 clipped into the wheel, -1.3 cut too much and showed the thigh (owner, 2026-12-02).
        FLARE, FLARE_FROM = 1.0, 57.5
        BOLT_SHIFT = 0.011                # the four bolts are drawn in the plate's texture: the top two are slid out of its window
        cache = {}

        def slice_at(z):
            key = round(z * 4)
            if key not in cache:
                cache[key] = body.leg_slice(z)
            return cache[key]

        def plan(k, mid, tris, pts=None):
            ext = [max(p[a] for p in pts) - min(p[a] for p in pts) for a in range(3)]
            if not (7.5 < ext[0] < 9.5 and ext[1] < 1.3 and 11.5 < ext[2] < 13.5 and mid[1] > 5.0):
                return None                  # only the flat front plate
            zmin = min(p[2] for p in pts)
            xs = [m(p)[0] for p in pts]
            xa, xb = min(xs), max(xs)        # the plate's own sides, in the left leg's space (outer, inner)

            def fn(v):
                vl = m(list(v))
                z = WHEEL_Z - NEW_H + (v[2] - zmin) * (NEW_H / ext[2])
                u = (vl[0] - xa) / (xb - xa)                       # 0 at the outer side, 1 at the inner
                flare = FLARE * max(0.0, min(1.0, (z - FLARE_FROM) / (WHEEL_Z - FLARE_FROM)))
                pa, pb = body.leg([XO - flare, YF, z]), body.leg([XI, YF, z])        # the side plates' front edges, as the fit places them
                p = [pa[i] + (pb[i] - pa[i]) * u for i in range(3)]
                cx, cy, rx, ry = slice_at(p[2])
                a = math.atan2(p[1] - cy, p[0] - cx)
                r = math.hypot(p[0] - cx, p[1] - cy)
                tau = max(0.0, min(THICK, vl[1] - Y0))             # how far this vertex is from the plate's back face
                r = r - THICK + tau                                # the front face flush with the side plates' edges
                surface = 1.0 / math.sqrt((math.cos(a) / rx) ** 2 + (math.sin(a) / ry) ** 2)
                r = max(r, surface + getattr(body, "leg_clear", 0.8) * 0.6 + tau)     # never inside the leg
                return (m([cx + r * math.cos(a), cy + r * math.sin(a), p[2]]), 0)

            def uv_fn(point, uv, v):
                if v[2] <= zmin + 0.5 * ext[2]:
                    return uv                                      # the bottom keeps its bolts: bolted on the original's top
                u_, v_ = struct.unpack("<2e", uv)
                return struct.pack("<2e", u_, v_ + BOLT_SHIFT)     # the top: further into the plate, past the bolts
            return fn, None, uv_fn
        return plan

    leg_tier = lambda side: part(side + "leg")
    pieces = [
        ("AssaultFrameChest", args.body, bi, [(part("front"), front), (part("rear"), chest(F.REAR))]),
        ("AssaultFrameLeftArm", args.body, bi, [(part("armleft"), arm("left"))]),
        ("AssaultFrameRightArm", args.body, bi, [(part("armright"), arm("right"))]),
        ("AssaultFrameLeftLeg", args.body, bi, [(part("leftleg"), leg("left"))]),        # + (part("leftleg"), front_copy("left")) brings the copied front thigh plate back
        ("AssaultFrameRightLeg", args.body, bi, [(part("rightleg"), leg("right"))]),     # + (part("rightleg"), front_copy("right")) brings it back
    ]
    # the channel the panels sit in is found on the left leg's frame without them
    frame_points["AssaultFrameLeftLeg"] = [vv[0] for vv in build_geometry(pieces[3][3][:1], bi)[0]]
    for name, container_path, index, sources in pieces:
        v, t, sh = build_geometry(sources, index)
        if (name.endswith("LeftLeg") or name.endswith("RightLeg")) and not args.no_outer_fix:
            v, swivels, lifted = clear_outer_leg(v, t, "left" if name.endswith("LeftLeg") else "right")
            print("  %s: swivel plates moved out %d, decal vertices lifted onto their surface %d" % (name, swivels, lifted))
        if name.endswith("LeftLeg") or name.endswith("RightLeg"):
            side_ = "left" if name.endswith("LeftLeg") else "right"
            flip_ = -1.0 if side_ == "right" else 1.0
            Z_STRAP = -78.0                    # the lower thigh, above the knee (owner)
            cxs, cys = body.leg_slice(Z_STRAP)[:2]
            # where the two raised side plates end at the back at that height (left leg's space): the cut outer plate and the thin inner one
            pl = [[flip_ * q[0][0], q[0][1], q[0][2]] for q in v]
            comps = components(t)
            sized = sorted(comps, key=len, reverse=True)
            outer_c = sized[0]
            inner_c = next((g for g in comps if 28 <= len(g) <= 36 and all(-7 < pl[i][0] < -1 for tr in [t[n_] for n_ in g] for i in tr)
                            and max(pl[i][2] for n_ in g for i in t[n_]) - min(pl[i][2] for n_ in g for i in t[n_]) > 18), None)

            def rear_angle(comp, fallback):
                near = [pl[i] for n_ in comp for i in t[n_] if abs(pl[i][2] - Z_STRAP) < 1.5 and pl[i][1] < cys]
                if not near:
                    return fallback
                p_ = min(near, key=lambda q: q[1])
                return math.degrees(math.atan2(p_[1] - cys, p_[0] - cxs)) % 360
            a_out = rear_angle(outer_c, 230.0) - 8.0
            a_in = (rear_angle(inner_c, 316.0) if inner_c else 316.0)
            a_in = a_in + 8.0 if a_in < 180 or a_in > 270 else a_in + 8.0
            if a_in < a_out:
                a_in += 360.0
            gv, gt = back_strap(body, side_, bi["LLeg_Thigh_Low_skin" if side_ == "left" else "RLeg_Thigh_Low_skin"], F.YELLOW_SPOT, F.YELLOW_PER_UNIT,
                                Z_STRAP, a_out, a_in)
            at = len(v)
            v = v + gv
            t = t + [tuple(at + i for i in tri) for tri in gt]
            print("  %s: back strap added at z %.0f: sweep %.0f to %.0f degrees, %d vertices, %d triangles" % (name, Z_STRAP, a_out, a_in, len(gv), len(gt)))
        before = facing(v, t)
        t, turned = (t, 0) if args.no_winding else fix_winding(v, t)
        print("  %s: frame triangles facing with their normals: %.0f%% before, %.0f%% after turning %d round" % (name, 100 * before, 100 * facing(v, t), turned))
        frame_points.setdefault(name, [vv[0] for vv in v])      # the left leg's is the base measurement, kept without the panel
        items = [{"kind": "frame", "name": name, "vertices": v, "tris": t, "shader_from": sh}]
        for file, rule, material, *fit in plates.get(name, []):
            items.append(plate_item(os.path.join(coa, file + ".nif"), rule, mat(material), nodes, *fit))
            print("  plate %s: kept %d of %d parts" % (file, items[-1]["kept"], items[-1]["of"]))
        write_piece(body_nif, items, name, os.path.join(out_dir, name + ".nif"))
    head_nif = n.Nif(args.head)
    v, t, sh = build_geometry([(part("head"), head)], skin_index(head_nif))
    t, turned = fix_winding(v, t)
    print("  AssaultFrameHead: triangles facing with their normals: %.0f%% (turned %d round)" % (100 * facing(v, t), turned))
    write_piece(head_nif, [{"kind": "frame", "name": "AssaultFrameHead", "vertices": v, "tris": t, "shader_from": sh}],
                "AssaultFrameHead", os.path.join(out_dir, "AssaultFrameHead.nif"))


if __name__ == "__main__":
    main()

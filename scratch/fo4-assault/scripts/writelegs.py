#!/usr/bin/env python3
"""Write the stealth set's two leg models (Assaultron's own metal legs fitted to the wetsuit body). Standard library.

  python3 -I writelegs.py EXTRACTED OUTDIR            (EXTRACTED holds wet/ and stealth-dominator/, see build.sh)

Each leg is ONE skinned shape on the Marine wetsuit container (as writeframe.py writes its pieces), made of:
  thigh   the robot leg's upper half, fitted with fitlib.leg (clearance 2.2, off the suit's surface), cut flat at the open knee
  shin    a copy of the body's own shin pushed out 0.6 along its normals (the body's bone weights come with it), cut flat top and bottom
  plate   the factory lower-leg plate over the shin, fitted close, cut flat
  pod     a generated dome on the front of the top of the shin, weighted to the calf bone (the robot's own knee ball is fused to its struts)
  foot    the robot foot, cut flat at the ankle
  heel    a generated half-shell cup round the back of the boot, weighted to the foot bone (the raised-heel look)
The positions are the ones fitshin.py draws. Material: Materials\\Assault\\AssaultBlack_Leg.BGSM (makeblack.py). Writes
OUTDIR/StealthLegLeft.nif and StealthLegRight.nif. Game-derived output: keep it out of every repo."""
import glob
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
import fitshin as FS  # noqa: E402

# robot bones the frame parts did not use, and the human bone that does the same job
WF.BONES.update({
    "LUpperLegBiped": "LLeg_Thigh_skin", "LUpperLegBipedTurn": "LLeg_Thigh_skin", "RUpperLegBiped": "RLeg_Thigh_skin", "RUpperLegBipedTurn": "RLeg_Thigh_skin",
    "LFootBiped": "LLeg_Foot", "LFootBipedTurn": "LLeg_Foot", "RFootBiped": "RLeg_Foot", "RFootBipedTurn": "RLeg_Foot",
})
MATERIAL = "Materials\\Assault\\AssaultBlack_Leg.BGSM"
UV = struct.pack("<2e", 0.5, 0.5)           # the material is one flat colour: any UV will do
SHIN_LIFT = 0.6
THIGH_LIFT = 0.8                    # the thigh stands off the body this far
THIGH_TOP = -54.0                   # just under the crotch: the pelvis stays the underarmor's
HEEL = False                        # the heel cup floated behind the calf in game (the worn boot is not the wetsuit's): off until measured on the real boot


def skin_index(nif):
    si = [k for k, _, _ in nif.blocks].index("BSSkin::Instance")
    o = nif.blocks[si][1]
    _, _, cnt = struct.unpack_from("<iiI", nif.d, o)
    refs = struct.unpack_from("<%di" % cnt, nif.d, o + 12)
    return {nif.av_object(r)[0]: i for i, r in enumerate(refs)}


def find(root, name):
    got = glob.glob(os.path.join(root, "stealth-dominator", "**", name), recursive=True)
    if not got:
        raise SystemExit("FAIL: %s is not under %s/stealth-dominator" % (name, root))
    return got[0]


def clip_z(vertices, tris, lo, hi):
    """Cut vertex tuples (point, uv, n, t, b, weights) flat at heights lo and hi; a new vertex copies the nearer end's normal and weights."""
    vertices = list(vertices)
    for plane, keep_above in ((lo, True), (hi, False)):
        out, cache = [], {}

        def cut(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                pa, pb = vertices[a][0], vertices[b][0]
                t = (plane - pa[2]) / (pb[2] - pa[2])
                src = vertices[a] if t < 0.5 else vertices[b]
                vertices.append(([pa[k] + t * (pb[k] - pa[k]) for k in range(3)],) + tuple(src[1:]))
                cache[key] = len(vertices) - 1
            return cache[key]

        for tri in tris:
            inside = [(vertices[i][0][2] >= plane) == keep_above for i in tri]
            k = sum(inside)
            if k == 3:
                out.append(tri)
            elif k:
                odd = inside.index(k == 1)
                a, b, c = tri[odd], tri[(odd + 1) % 3], tri[(odd + 2) % 3]
                ab, ac = cut(a, b), cut(a, c)
                out += [(a, ab, ac)] if k == 1 else [(ab, b, c), (ab, c, ac)]
        tris = out
    used = sorted({i for t in tris for i in t})
    idx = {i: j for j, i in enumerate(used)}
    return [vertices[i] for i in used], [tuple(idx[i] for i in t) for t in tris]


def merge(parts):
    verts, tris = [], []
    for v, t in parts:
        tris += [tuple(i + len(verts) for i in tr) for tr in t]
        verts += v
    return verts, tris


def generated(points, tris, bone, around):
    """Vertex tuples for a generated mesh: normals from its triangles (turned to point away from `around(point)`), the given bone at weight 1."""
    nm = [[0.0, 0.0, 0.0] for _ in points]
    for a, b, c in tris:
        g = F.cross(F.sub(points[b], points[a]), F.sub(points[c], points[a]))
        for i in (a, b, c):
            nm[i] = F.add(nm[i], g)
    nm = [WF.unit(v) for v in nm]
    flip = sum(F.dot(nm[i], F.sub(points[i], around(points[i]))) for i in range(len(points)))
    if flip < 0:
        nm = [[-c for c in v] for v in nm]
    out = []
    for p, v in zip(points, nm):
        t = WF.unit(F.cross(v, [0.0, 0.0, 1.0]) if abs(v[2]) < 0.9 else F.cross(v, [1.0, 0.0, 0.0]))
        out.append((p, UV, v, t, WF.unit(F.cross(v, t)), [(bone, 1.0)]))
    return out, list(tris)


def build_leg(side, ctx):
    fit, fit_plate, bi, bverts, btris, bdec = ctx["fit"], ctx["fit_plate"], ctx["bi"], ctx["bverts"], ctx["btris"], ctx["bdec"]
    sgn = -1 if side == "left" else 1
    pre = "L" if side == "left" else "R"
    sh_from = None
    parts = []

    def robot(path, zone, lift, window, fitter, off_centre=0.0):
        nonlocal sh_from
        def plan(k, mid, tris, pts=None):
            fn = lambda v: (FS.fitted(fitter, v, True, lift), v)
            drop = lambda ex: not (sgn * sum(e[0] for e in ex) / 3 > off_centre and zone(sum(e[2] for e in ex) / 3))
            return fn, drop
        v, t, sh = WF.build_geometry([(path, plan)], bi)
        sh_from = sh_from or sh
        v, t = clip_z(v, t, *window)
        t, _ = WF.fix_winding(v, t)
        return v, t

    parts.append(robot(ctx["legs"], lambda z: z < 12, 1.0, (-125.0, FS.FOOT_TOP), fit))                        # foot
    plate = ctx["plate_" + side]
    parts.append(robot(plate, lambda z: True, FS.PLATE_LIFT, (FS.PLATE_LO, FS.PLATE_HI), fit_plate))           # plate
    # the thigh and the shin: the body's own surface (its weights too), pushed out along its normals, cut flat
    def body_shell(lo_z, hi_z, lift, window):
        on = lambda p: sgn * p[0] > 0.5 and lo_z <= p[2] <= hi_z
        ok = {i for i, p in enumerate(bverts) if on(p)}
        used = sorted(ok)
        idx = {i: j for j, i in enumerate(used)}
        sv = [(F.add(bdec[i][0], F.mul(bdec[i][2], lift)), UV, bdec[i][2], bdec[i][3], bdec[i][4], bdec[i][5]) for i in used]
        st = [tuple(idx[i] for i in t) for t in btris if all(i in ok for i in t)]
        return clip_z(sv, st, *window)
    parts.append(body_shell(-90.0, THIGH_TOP + 4.0, THIGH_LIFT, (FS.THIGH_LO, THIGH_TOP)))           # thigh, crotch to just above the knee
    parts.append(body_shell(-118.0, -80.0, SHIN_LIFT, (FS.SHIN_LO, FS.SHIN_HI)))                              # shin
    # the pod (and, when HEEL is on, the heel cup)
    k = 0 if side == "left" else 1
    pod = FS.rigid_pods(fit, None)[k]
    mid_z = FS.POD_Z
    cx, cy, rx, ry = fit.leg_slice(mid_z)
    pod_ref = [sgn * abs(cx), cy + FS.POD_FRONT * ry, mid_z]
    parts.append(generated(pod[0]["verts"], pod[1], bi[pre + "Leg_Calf_skin"], lambda p, r=pod_ref: [r[0], r[1] - 1.0, p[2] if abs(p[2] - r[2]) < 0.01 else r[2]]))
    if HEEL:
        heel = FS.heels(fit)[k]
        bf = fit.foot
        hx = bf["cx"] if side == "left" else -bf["cx"]
        parts.append(generated(heel[0]["verts"], heel[1], bi[pre + "Leg_Foot"], lambda p: [hx, bf["cy"], p[2]]))
    verts, tris = merge(parts)
    return verts, tris, sh_from


def main():
    root, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    body_nif = n.Nif(os.path.join(root, "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif"))
    shape = list(body_nif.shapes())[0]
    bverts, btris = shape["verts"], [tuple(t) for t in shape["tris"]]
    rs = WF.raw_shape(body_nif)
    bdec = [WF.decode(r, rs["stride"]) for r in rs["raw"]]
    tri_pts = [(bverts[a], bverts[b], bverts[c]) for a, b, c in btris]
    ctx = {"fit": F.Body(bverts, clear=2.2, tris=tri_pts), "fit_plate": F.Body(bverts, clear=FS.PLATE_CLEAR, tris=tri_pts),
           "bi": skin_index(body_nif), "bverts": bverts, "btris": btris, "bdec": bdec,
           "legs": find(root, "dlc01_legsassaultron.nif"),
           "plate_left": find(root, "legleftarmorassaultronlow.nif"), "plate_right": find(root, "legrightarmorassaultronlow.nif")}
    for side in ("left", "right"):
        name = "StealthLeg%s" % side.capitalize()
        v, t, sh = build_leg(side, ctx)
        before = WF.facing(v, t)
        t, turned = WF.fix_winding(v, t)
        print("  %s: %d vertices, %d triangles; facing with their normals %.0f%% before, %.0f%% after turning %d round" % (name, len(v), len(t), 100 * before, 100 * WF.facing(v, t), turned))
        if len(v) > 65000:
            raise SystemExit("FAIL: too many vertices for one shape")
        WF.write_piece(body_nif, [{"kind": "frame", "name": name, "vertices": v, "tris": t, "shader_from": sh, "material": MATERIAL}],
                       name, os.path.join(outdir, name + ".nif"))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""A metal cuff round the forearm (owner, 2026-12-03: "some sort of metal cuff around the right forearm", on the rough Rust Devils frames).

No vanilla part is a forearm ring (every Wasteland arm piece sits at the shoulder), so this is generated: a short band built on the forearm bone's own axis
(elbow joint to hand joint, the same axis the sleeves are cut on), standing off the wetsuit sleeve's real surface, skinned rigidly to the forearm's swing bone
(a ring looks the same however the twist bones turn it). Built in the left arm's frame and mirrored for the right. Textured from a plain spot of the frame's own
plating (the median UV of one of its parts) at a flat projection, so it takes the same material and paint. Standard library."""
import math
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import fitlib as F  # noqa: E402

CUFF_AT, CUFF_LEN = 11.5, 9.0      # centre and length along the forearm axis from the elbow joint (the forearm is 18.5 long; the sleeve starts about 4 out): about half of it (owner: 3.0 long was decent but short)
CUFF_THICK, CUFF_CLEAR = 0.9, 0.35  # wall thickness and standoff from the sleeve's surface
RIM_LEN, RIM_THICK = 0.7, 0.45      # a thin raised rim at each edge, so the band reads as a cuff and not a pipe
STEP = 2.0                         # spacing of the stations along a long band's top
SEGMENTS = 40
PER_UNIT = 0.0006                   # texture units per unit of length (flat projection; Alexandria fo4-nif-models)


def unit(a):
    m = math.sqrt(sum(c * c for c in a))
    return [c / m for c in a] if m > 1e-9 else [1.0, 0.0, 0.0]


def basis(axis):
    """Two unit vectors square to the axis."""
    helper = [0.0, 0.0, 1.0] if abs(axis[2]) < 0.9 else [1.0, 0.0, 0.0]
    u = unit(F.cross(axis, helper))
    return u, unit(F.cross(axis, u))


def surface_radii(body_verts, He, fh, u, v, d_at, segments):
    """The sleeve's radius round the axis at distance d_at from the elbow, per angle: the farthest wetsuit vertex within a narrow wedge and a short slice
    (the forearm is not round). Only the left forearm's vertices (x below -9, within 9 units of the axis) count."""
    best = [0.0] * segments
    for p in body_verts:
        q = p if p[0] < 0 else [-p[0], p[1], p[2]]
        d = F.dot(F.sub(q, He), fh)
        if abs(d - d_at) > 1.5 or q[0] > -9.0:
            continue
        rel = F.sub(q, F.add(He, F.mul(fh, d)))
        r = math.sqrt(sum(c * c for c in rel))
        if r > 9.0:
            continue
        a = math.atan2(F.dot(rel, v), F.dot(rel, u)) % (2 * math.pi)
        k = int(a / (2 * math.pi) * segments) % segments
        for kk in (k - 1, k, k + 1):                    # spread each vertex to its neighbours so no wedge is empty
            best[kk % segments] = max(best[kk % segments], r)
    holes = [k for k, r in enumerate(best) if r == 0.0]
    if holes:
        known = [r for r in best if r > 0.0]
        fill = sum(known) / len(known) if known else 4.0
        best = [r if r > 0.0 else fill for r in best]
    # the sleeve is low-poly and the wedges disagree: take the local maximum (so the band never sinks into the sleeve), then blur it round,
    # so the rims are a smooth curve and not a scalloped edge
    n = len(best)
    env = [max(best[(k + j) % n] for j in range(-3, 4)) for k in range(n)]
    for _ in range(4):
        env = [(env[(k - 1) % n] + 2 * env[k] + env[(k + 1) % n]) / 4.0 for k in range(n)]
    return env


def cuff(body_verts, info, bone, uv_spot, right=True, at=CUFF_AT, length=CUFF_LEN):
    """vertices [(point, uv bytes, normal, tangent, bitangent, [(bone, weight)])] and triangles of the cuff (the winding is not checked: pass them through
    writeframe.fix_winding). `bone` is the skin index of the forearm swing bone; `uv_spot` is the (u, v) the flat projection starts from."""
    He, fh = info["He"], info["fh"]
    u, v = basis(fh)
    segs = SEGMENTS
    half = length / 2.0
    top, rim = CUFF_THICK, CUFF_THICK + RIM_THICK
    # outline along the axis: (offset from the centre, height above the sleeve's surface); a band with a raised rim at each edge, and stations along the top
    # every STEP units, because a long band must follow the forearm's taper (the radius is measured at each station, not once)
    n_top = max(1, int(round((length - 2 * RIM_LEN) / STEP)))
    tops = [(-half + RIM_LEN + (length - 2 * RIM_LEN) * i / n_top, top) for i in range(n_top + 1)]
    profile = [(-half, 0.0), (-half, rim), (-half + RIM_LEN, rim)] + tops + [(half - RIM_LEN, rim), (half, rim), (half, 0.0)]
    stations = sorted({round(o, 4) for o, _ in profile})
    radii_at = {o: surface_radii(body_verts, He, fh, u, v, at + o, segs) for o in stations}
    radii = radii_at[stations[0]]
    verts, tris = [], []
    flip = (lambda p: [-p[0], p[1], p[2]]) if right else (lambda p: list(p))       # built in the left arm's frame (x below 0), mirrored for the right

    def point(k, off, out):
        a = 2 * math.pi * k / segs
        r = radii_at[round(off, 4)][k % segs] + CUFF_CLEAR + out
        radial = F.add(F.mul(u, math.cos(a)), F.mul(v, math.sin(a)))
        return F.add(F.add(He, F.mul(fh, at + off)), F.mul(radial, r)), radial

    def quad(corners, normals):
        """corners: four (point, s, t) in order round the quad; normals: four, one per corner (smooth round the ring); tangent along the arc, bitangent along the axis."""
        base = len(verts)
        for (p, s, t), nm in zip(corners, normals):
            n = unit(nm)
            verts.append((flip(p), struct.pack("<2e", uv_spot[0] + PER_UNIT * s, uv_spot[1] + PER_UNIT * t), unit(flip(n)),
                          unit(flip(unit(F.cross(n, fh)))), unit(flip(fh)), [(bone, 1.0)]))
        tris.extend([(base, base + 1, base + 2), (base, base + 2, base + 3)])

    for k in range(segs):
        k2 = k + 1
        s1, s2 = k * 2.0, k2 * 2.0                     # arc length is about the same all the way round: a coarse flat projection is plenty
        for (o1, h1), (o2, h2) in zip(profile[:-1], profile[1:]):
            p11, r1 = point(k, o1, h1)
            p12, r2 = point(k2, o1, h1)
            p22, _ = point(k2, o2, h2)
            p21, _ = point(k, o2, h2)
            if abs(o2 - o1) < 1e-9:                    # a wall square to the axis: a step up faces back along it, a step down faces forward
                nm = [F.mul(fh, -1.0 if h2 > h1 else 1.0)] * 4
            else:                                      # a sloping or flat face: each corner's own radial direction, tilted by the slope (smooth round the ring)
                slope = (h2 - h1) / (o2 - o1)
                tilt = lambda r: F.sub(r, F.mul(fh, slope))
                nm = [tilt(r1), tilt(r2), tilt(r2), tilt(r1)]
            quad([(p11, s1, o1), (p12, s2, o1), (p22, s2, o2), (p21, s1, o2)], nm)
        # the inside, so the band is closed from every side
        for o1, o2 in zip(stations[:-1], stations[1:]):
            pa, ra = point(k, o1, 0.0)
            pb, rb = point(k2, o1, 0.0)
            pc, _ = point(k2, o2, 0.0)
            pd, _ = point(k, o2, 0.0)
            quad([(pa, s1, o1), (pb, s2, o1), (pc, s2, o2), (pd, s1, o2)], [F.mul(ra, -1.0), F.mul(rb, -1.0), F.mul(rb, -1.0), F.mul(ra, -1.0)])
    print("  cuff: %d vertices, %d triangles, at %.1f along the forearm, %.1f long, radius %.1f to %.1f" % (len(verts), len(tris), at, length, min(radii), max(radii)))
    return verts, tris

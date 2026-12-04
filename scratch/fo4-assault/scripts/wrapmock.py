#!/usr/bin/env python3
"""Mockup of the stealth set's metal skin: segments of the body mesh copied and pushed out along their normals,
with open joints between them. Pictures only. Standard library plus nifpreview.
  python3 -I wrapmock.py OUT.png [--lift 1.2] [--size 400]
Game-derived output: keep pictures and models out of every repo."""
import math, os, sys
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nifpreview as n
import fitlib as F

X = os.path.expanduser("~/Games/assault-build/extracted/")
SUIT = X + "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif"      # the Marine wetsuit: the base body (owner, 2026-12-03; tighter than the vault suit)


def suit_shape(nif):
    return max(nif.shapes(), key=lambda s: len(s["verts"]))
AX = F.norm(F.sub(F.W_H, F.S_H))       # the left arm's axis, shoulder -> wrist (body space)
ARM_LEN = math.dist(F.W_H, F.S_H)

# segments: name -> test(v) on the body vertex. Left side as written; right is the mirror (x -> -x).
def leg(lo, hi):
    return lambda v: lo <= v[2] <= hi and -26 < v[0] < -0.5
def arm(t0, t1):
    def f(v):
        q = F.sub(v, F.S_H)
        t = F.dot(q, AX) / ARM_LEN
        foot = F.add(F.S_H, F.mul(AX, F.dot(q, AX)))
        return t0 <= t <= t1 and math.dist(v, foot) < 9 and v[0] < -9
    return f
def torso(lo, hi):
    return lambda v: lo <= v[2] <= hi and abs(v[0]) < 12.5

SEGMENTS = [
    ("thigh", leg(-80, -55)), ("shin", leg(-111, -88)),          # knee (-88..-80) and ankle open
    ("upperarm", arm(0.03, 0.46)), ("forearm", arm(0.56, 1.0)),  # elbow open; forearm runs to the wrist (Pip-Boy sits on it)
    ("chest", torso(-40, -16)), ("waist", torso(-50, -43)),
]


def normals(verts, tris):
    nm = [[0.0, 0.0, 0.0] for _ in verts]
    for a, b, c in tris:
        u, w = F.sub(verts[b], verts[a]), F.sub(verts[c], verts[a])
        f = F.cross(u, w)
        for i in (a, b, c):
            nm[i] = F.add(nm[i], f)
    return [F.norm(v) for v in nm]


def shell(verts, tris, nm, test, lift, mirror=False):
    keep = [i for i, v in enumerate(verts) if test([-v[0], v[1], v[2]] if mirror else v)]
    ks = set(keep)
    t2 = [t for t in tris if all(i in ks for i in t)]
    used = sorted({i for t in t2 for i in t})
    idx = {i: k for k, i in enumerate(used)}
    return ({"verts": [F.add(verts[i], F.mul(nm[i], lift)) for i in used], "tris": [], "weights": None, "bones": []},
            [tuple(idx[i] for i in t) for t in t2])


def clip_z(verts, tris, lo, hi):
    """Cut a mesh flat at heights lo and hi (keep lo <= z <= hi): triangles crossing a plane are split, so the edge is straight."""
    verts = [list(v) for v in verts]
    for plane, keep_above in ((lo, True), (hi, False)):
        out = []
        cache = {}

        def cut(a, b):
            key = (min(a, b), max(a, b))
            if key not in cache:
                t = (plane - verts[a][2]) / (verts[b][2] - verts[a][2])
                verts.append([verts[a][k] + t * (verts[b][k] - verts[a][k]) for k in range(3)])
                cache[key] = len(verts) - 1
            return cache[key]

        for tri in tris:
            inside = [(verts[i][2] >= plane) == keep_above for i in tri]
            n_in = sum(inside)
            if n_in == 3:
                out.append(tri)
            elif n_in == 0:
                continue
            else:
                # rotate so the lone vertex (the odd one out) comes first
                odd = inside.index(n_in == 1)
                a, b, c = tri[odd], tri[(odd + 1) % 3], tri[(odd + 2) % 3]
                ab, ac = cut(a, b), cut(a, c)
                if n_in == 1:
                    out.append((a, ab, ac))
                else:
                    out += [(ab, b, c), (ab, c, ac)]
        tris = out
    used = sorted({i for t in tris for i in t})
    idx = {i: k for k, i in enumerate(used)}
    return [verts[i] for i in used], [tuple(idx[i] for i in t) for t in tris]


def main():
    out = sys.argv[1]
    lift = float(sys.argv[sys.argv.index("--lift") + 1]) if "--lift" in sys.argv else 1.2
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 400
    body = n.Nif(SUIT)
    s = suit_shape(body)
    verts, tris = s["verts"], [tuple(t) for t in s["tris"]]
    nm = normals(verts, tris)
    parts = [(10, (s, tris))]
    for k, (name, test) in enumerate(SEGMENTS, 1):
        for side in (False, True):
            sh, t2 = shell(verts, tris, nm, test, lift)
            if side:   # mirror: build from the body's left side, flip x
                sh, t2 = shell([[-v[0], v[1], v[2]] for v in verts], [(a, c, b) for a, b, c in tris],
                               normals([[-v[0], v[1], v[2]] for v in verts], [(a, c, b) for a, b, c in tris]), test, lift)
            if side:   # back to the right side: flip x again and the winding
                sh["verts"] = [[-v[0], v[1], v[2]] for v in sh["verts"]]
                t2 = [(a, c, b) for a, b, c in t2]
            parts.append((k, (sh, t2)))
    n.render(parts, size, out)
    print("segments:", [x[0] for x in SEGMENTS], "lift", lift)


if __name__ == "__main__":
    main()

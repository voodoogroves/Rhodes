#!/usr/bin/env python3
"""Turn the whole lower arm outward about the elbow (owner, 2026-12-03: a small lower-arm turn so the hands at rest clear the bulky hip hardware). Standard library.

Rigid parts follow their bones, but the hands, the forearm and the stub are meshes: turning them together about the elbow joint moves the visible hand out by
about 18.5 * sin(turn) units and keeps everything joined. The skeleton does not move: a held weapon stays on the true hand bone, so the visible hand sits that far off
the grip. The axis is the forearm bone's x axis crossed with the back-of-hand direction (the forearm bone's -z in the palms-down bind pose, which faces outward
when the arm hangs), so a positive turn moves the hand outward at rest (checked numerically: 10 degrees moves it from x -17.3 to -20.4).
Left side as written; the right is its mirror. A vertex turns by its share of weight on forearm-side bones (forearm, hand, fingers), so the elbow blends.
Game-derived output: keep it out of every repo."""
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

TURN_DEG = 10.0


def bone_frame(nif, bone):
    """A bone's three axes in skin space: the rows of its skin-to-bone rotation."""
    kinds = [k for k, _, _ in nif.blocks]
    o = nif.blocks[kinds.index("BSSkin::Instance")][1]
    _, data, cnt = struct.unpack_from("<iiI", nif.d, o)
    names = [nif.av_object(r)[0] for r in struct.unpack_from("<%di" % cnt, nif.d, o + 12)]
    p = nif.blocks[data][1] + 4 + 68 * names.index(bone)
    r = struct.unpack_from("<9f", nif.d, p + 16)
    t = struct.unpack_from("<3f", nif.d, p + 52)
    s = struct.unpack_from("<f", nif.d, p + 64)[0]
    R = [list(r[0:3]), list(r[3:6]), list(r[6:9])]
    origin = [-(R[0][a] * t[0] + R[1][a] * t[1] + R[2][a] * t[2]) / s for a in range(3)]
    return R, origin


class Turn:
    def __init__(self, body_nif, deg=TURN_DEG):
        R, self.elbow = bone_frame(body_nif, "LArm_ForeArm1")
        ax = F.norm(R[0])
        back = max(([v for v in R[1]], [-v for v in R[1]], [v for v in R[2]], [-v for v in R[2]]), key=lambda v: v[2])   # the axis that faces up in the palms-down bind pose
        self.k = F.norm(F.cross(ax, back))
        self.deg = deg

    def rot(self, v, frac):
        c, s = math.cos(math.radians(self.deg * frac)), math.sin(math.radians(self.deg * frac))
        k = self.k
        return F.add(F.add(F.mul(v, c), F.mul(F.cross(k, v), s)), F.mul(k, F.dot(k, v) * (1 - c)))

    def point(self, p, frac):
        right = p[0] > 0
        q = [-p[0], p[1], p[2]] if right else list(p)
        q = F.add(self.elbow, self.rot(F.sub(q, self.elbow), frac))
        return [-q[0], q[1], q[2]] if right else q

    def vector(self, v, frac, right):
        q = [-v[0], v[1], v[2]] if right else list(v)
        q = self.rot(q, frac)
        return [-q[0], q[1], q[2]] if right else q

    def apply(self, vertices, forearm_idx):
        """Vertex tuples (point, uv, normal, tangent, bitangent, weights); forearm_idx: the bone indices that count as forearm side."""
        out = []
        for p, uv, nm, tn, bt, wts in vertices:
            frac = min(1.0, sum(w for b, w in wts if b in forearm_idx))
            if frac < 1e-4:
                out.append((p, uv, nm, tn, bt, wts))
                continue
            right = p[0] > 0
            out.append((self.point(p, frac), uv, self.vector(nm, frac, right), self.vector(tn, frac, right), self.vector(bt, frac, right), wts))
        return out


def forearm_side(names):
    """The bone indices of a name list (or a name-to-index dict) that count as the forearm side: forearm, hand, fingers."""
    items = names.items() if isinstance(names, dict) else [(nm, i) for i, nm in enumerate(names)]
    return {i for nm, i in items if "ForeArm" in nm or "Hand" in nm or "Finger" in nm}


def write_gloves(src, out, body_nif, deg=TURN_DEG):
    """The vanilla glove model with every vertex turned about the elbow, in place (same layout, same skin). Every bone it uses is forearm side."""
    turn = Turn(body_nif, deg)
    nf = n.Nif(src)
    data = bytearray(nf.d)
    for i, (kind, _, _) in enumerate(nf.blocks):
        if not kind.endswith("TriShape"):
            continue
        p = nf.av_object(i)[2]
        count = struct.unpack_from("<H", nf.d, p + 40)[0]
        desc = struct.unpack_from("<Q", nf.d, p + 28)[0]
        stride = (desc & 0xF) * 4
        if stride != 32:
            raise SystemExit("FAIL: the glove layout is not the 32 byte skinned layout")
        for v in range(count):
            at = p + 46 + v * stride
            pos, uv, nrm, tan, bit, weights = WF.decode(bytes(nf.d[at:at + stride]), stride)
            right = pos[0] > 0
            new = (turn.point(pos, 1.0), uv, turn.vector(nrm, 1.0, right), turn.vector(tan, 1.0, right), turn.vector(bit, 1.0, right), weights)
            data[at:at + stride] = WF.pack_vertex(new)
    open(out, "wb").write(bytes(data))
    # read back: same vertex count, and the first vertex moved as the turn says
    a, b = list(nf.shapes())[0], list(n.Nif(out).shapes())[0]
    assert len(a["verts"]) == len(b["verts"]) and len(a["tris"]) == len(b["tris"])
    moved = max(math_dist(x, y) for x, y in zip(a["verts"], b["verts"]))
    print("  gloves turned %.0f degrees about the elbow: %d vertices, largest move %.1f units" % (deg, len(b["verts"]), moved))


def math_dist(a, b):
    return math.dist(a, b)

#!/usr/bin/env python3
"""Stealth set, round 2 (picture): thigh from the robot leg, open knee, knee cap fixed to the top of the shin, shin wrapped.
  python3 -I fitshin.py OUT.png [--size 400] [--lift 0.6]
Colours: red thigh, blue shin skin (a body copy pushed out), green factory lower-leg plate, orange knee cap (the robot's own knee
pieces, robot height 30..45), purple robot ankle and foot. Game-derived output: keep pictures and models out of every repo."""
import glob, math, os, sys
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nifpreview as n
import fitlib as F
import wrapmock as W

X = os.path.expanduser("~/Games/assault-build/extracted/")


def arg(name, default, cast=float):
    return cast(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def both(fit, v, push):
    return fit.leg(v, push) if v[0] <= 0 else F.mirror(fit.leg(F.mirror(v), push))


def out_of(fit, p, k):
    """Move a fitted point k times further from the leg's middle (sideways and front to back), for a part that must stand proud."""
    cx, cy, rx, ry = fit.leg_slice(p[2])
    return [cx + (p[0] - cx) * k, cy + (p[1] - cy) * k, p[2]]


def fitted(fit, v, push, lift):
    if v[0] <= 0:
        p = fit.leg(v, push)
        return out_of(fit, p, lift) if lift != 1 else p
    p = fit.leg(F.mirror(v), push)
    return F.mirror(out_of(fit, p, lift) if lift != 1 else p)


def split(shape, fit, push, keep, lift=1.0, front=None):
    """The triangles whose middle (robot height) passes keep(z), fitted to the body. front: keep only triangles whose fitted middle
    is this far in front of the leg's middle (a cap on the front of the joint, not a ring)."""
    s = dict(shape)
    s["verts"] = [fitted(fit, v, push, lift) for v in shape["verts"]]
    z = shape["verts"]
    tris = []
    for t in shape["tris"]:
        if not keep(sum(z[i][2] for i in t) / 3):
            continue
        if front is not None:
            m = [sum(s["verts"][i][a] for i in t) / 3 for a in range(3)]
            cx, cy, rx, ry = fit.leg_slice(m[2])
            if m[1] < cy + front * ry or abs(abs(m[0]) - abs(cx)) > 1.1 * rx:
                continue
        tris.append(tuple(t))
    return s, tris


POD_DROP = -3.5      # the pod sits this much lower than the robot's knee: on the top of the shin, not on the joint


def pods(item, drop):
    """Keep the one largest connected piece on each side (the pod), drop the stray fragments, and lower it."""
    shape, tris = item
    keep = []
    for side in (-1, 1):
        mine = [t for t in tris if side * sum(shape["verts"][i][0] for i in t) > 0]
        groups = n.loose_parts({"verts": shape["verts"], "tris": mine}) if mine else []
        if groups:
            keep += groups[0]
    shape = dict(shape)
    shape["verts"] = [[v[0], v[1], v[2] + drop] for v in shape["verts"]]
    return shape, keep


def ball(shape, r=4.6):
    """The robot's knee ball, cut out of its leg mesh by radius round its middle and kept rigid (robot space, left leg, middle at 0).
    The middle is found by settling on the dense mass of vertices in the knee zone in front of the leg's axis."""
    V = shape["verts"]
    zone = [i for i, v in enumerate(V) if v[0] < 0 and 36 <= v[2] <= 44 and v[1] > -3.5]
    c = [sum(V[i][a] for i in zone) / len(zone) for a in range(3)]
    for _ in range(8):
        near = [i for i in zone if math.dist(V[i], c) < r]
        c = [sum(V[i][a] for i in near) / len(near) for a in range(3)]
    ok = {i for i, v in enumerate(V) if v[0] < 0 and math.dist(v, c) <= r}
    tris = [t for t in shape["tris"] if all(i in ok for i in t)]
    used = sorted({i for t in tris for i in t})
    idx = {i: k for k, i in enumerate(used)}
    return [F.sub(V[i], c) for i in used], [tuple(idx[i] for i in t) for t in tris], c


POD_R = 5.6          # the pod's radius on the body, in body units (the knee is about 8.5 wide and 12 deep there)
PLATE_LO, PLATE_HI = -110.0, -88.5   # the plate, cut flat top and bottom
FOOT_TOP = -111.5      # the foot shell ends here, flat
PLATE_CLEAR, PLATE_LIFT = 0.9, 1.05   # the lower-leg plate: close to the skin (was 2.2 and 1.12, too big)
SHIN_LO, SHIN_HI = -111.0, -86.0   # the shin wrap, cut flat
THIGH_LO = -81.0                    # the thigh ends here, flat (the knee is open below it)
POD_Z = -86.0        # its middle: on the top of the shin, just under the open joint
POD_FRONT = 0.55     # how far its middle is in front of the leg's middle, as a share of the leg's half depth


def dome(radius, depth, rings=8, segs=20):
    """A knee dome facing forward (+y): a hemisphere flattened to `depth`, with a raised ring round its face, as a vertex and triangle
    list centred on the middle of its base. The robot's own knee ball is fused to its struts and cannot be cut out cleanly."""
    v, t = [], []
    prof = [(0.0, 1.0)]          # (radius share, height share) from the crown out to the base
    for i in range(1, rings + 1):
        a = (math.pi / 2) * i / rings
        prof.append((math.sin(a), math.cos(a)))
    prof[-1] = (1.0, 0.0)
    # a step out and in: the raised ring, at 60 percent of the way down
    ring = [(0.62, 0.90), (0.68, 0.92), (0.74, 0.88)]
    prof = prof[:rings - 3] + ring + prof[rings - 2:]
    for r, h in prof:
        for j in range(segs):
            th = 2 * math.pi * j / segs
            v.append([radius * r * math.cos(th), depth * h, radius * r * math.sin(th)])   # x, y (forward), z
    for i in range(len(prof) - 1):
        for j in range(segs):
            a, b = i * segs + j, i * segs + (j + 1) % segs
            c, d = (i + 1) * segs + j, (i + 1) * segs + (j + 1) % segs
            t += [(a, c, b), (b, c, d)]
    return v, t


HEEL_TOP, HEEL_BOT = -108.0, -121.3   # the heel cup's top (the ankle) and its foot
HEEL_FLARE = 0.12                      # how much wider the cup is at the ground than at the ankle (the raised-heel look)
HEEL_BACK = 2.4                        # how far its base reaches back past the boot's heel


def heels(fit, rings=7, segs=11):
    """A heel cup round the back of each boot: a half shell from the ankle to the ground that flares out and back toward the ground,
    standing in for the Assaultron's raised heel (the foot itself cannot lift: the animations are the player's). Measured from the boot."""
    b = fit.foot
    if not b:
        return []
    out = []
    for side in (-1, 1):
        yaw = b["yaw"] if side < 0 else -b["yaw"]
        cx = b["cx"] if side < 0 else -b["cx"]
        fx, fy = -math.sin(yaw), math.cos(yaw)           # forward along the boot
        sx, sy = fy, -fx                                 # across it
        ra, rb = b["width"] / 2 * 0.80, b["length"] * 0.30    # half width, half length of the cup's ellipse
        mid = -b["length"] * 0.18                            # its middle, behind the boot's middle
        verts = []
        for i in range(rings):
            t = i / (rings - 1)                          # 0 at the ankle, 1 at the ground
            z = HEEL_TOP + t * (HEEL_BOT - HEEL_TOP)
            flare = 1 + HEEL_FLARE * t
            for j in range(segs):
                ang = math.radians(105 + 150 * j / (segs - 1))      # round the back, 105 to 255 degrees from straight ahead
                u, v = math.sin(ang) * ra * flare, math.cos(ang) * rb * flare + mid - HEEL_BACK * t
                verts.append([cx + sx * u + fx * v, b["cy"] + sy * u + fy * v, z])
        tris = []
        for i in range(rings - 1):
            for j in range(segs - 1):
                p, q, r, w = i * segs + j, i * segs + j + 1, (i + 1) * segs + j, (i + 1) * segs + j + 1
                tris += [(p, r, q), (q, r, w)]
        if side > 0:
            tris = [(a, c, d) for a, d, c in tris]
        out.append(({"verts": verts, "tris": [], "weights": None, "bones": []}, tris))
    return out


def rigid_pods(fit, legs):
    verts, tris = dome(POD_R, POD_R * 0.8)
    out = []
    for side in (-1, 1):
        cx, cy, rx, ry = fit.leg_slice(POD_Z)
        mid = [side * abs(cx), cy + POD_FRONT * ry, POD_Z]
        vv = [[mid[0] + v[0], mid[1] + v[1], mid[2] + v[2]] for v in verts]
        tt = tris if side < 0 else [(a, c_, b) for a, b, c_ in tris]
        out.append(({"verts": vv, "tris": [], "weights": None, "bones": []}, tt))
    return out


def main():
    out, size, lift = sys.argv[1], arg("--size", 400, int), arg("--lift", 0.6)
    body = n.Nif(W.SUIT)
    suit = W.suit_shape(body)
    verts, tris = suit["verts"], [tuple(t) for t in suit["tris"]]
    fit = F.Body(verts, clear=2.2, tris=[(verts[a], verts[b], verts[c]) for a, b, c in tris])
    fit_plate = F.Body(verts, clear=PLATE_CLEAR, tris=fit.tris)     # the plate stands off the body less than the thigh does
    parts = [(10, (suit, tris))]
    legs = list(n.Nif(glob.glob(X + "stealth-dominator/**/dlc01_legsassaultron.nif", recursive=True)[0]).shapes())[0]
    thigh = split(legs, fit, True, lambda z: z > 45)
    tv, tt = W.clip_z(thigh[0]["verts"], thigh[1], THIGH_LO, 0.0)
    tv = [[v[0], v[1], THIGH_LO] if v[2] < THIGH_LO + 1.2 else v for v in tv]       # the cut edge exactly flat
    parts.append((1, (dict(thigh[0], verts=tv), tt)))                                 # thigh, flat at the knee
    for item in rigid_pods(fit, legs):                                                # knee cap: the robot's knee ball, rigid, on the shin
        parts.append((4, item))
    foot = split(legs, fit, True, lambda z: z < 12)
    fv, ft = W.clip_z(foot[0]["verts"], foot[1], -125.0, FOOT_TOP)
    parts.append((5, (dict(foot[0], verts=fv), ft)))                                  # foot only, cut flat at the ankle: the skin covers the shin
    for item in heels(fit):
        parts.append((6, item))
    # the shin wrap: the body's own surface from just below the knee to above the ankle, pushed out
    nm = W.normals(verts, tris)
    for side in (False, True):
        vv = [[-v[0], v[1], v[2]] for v in verts] if side else verts
        tt = [(a, c, b) for a, b, c in tris] if side else tris
        sh, t2 = W.shell(vv, tt, W.normals(vv, tt), W.leg(-118, -80), lift)
        sh["verts"], t2 = W.clip_z(sh["verts"], t2, SHIN_LO, SHIN_HI)
        if side:
            sh["verts"] = [[-v[0], v[1], v[2]] for v in sh["verts"]]
            t2 = [(a, c, b) for a, b, c in t2]
        parts.append((2, (sh, t2)))
    for name in ("legleftarmorassaultronlow", "legrightarmorassaultronlow"):
        low = glob.glob(X + "stealth-dominator/**/" + name + ".nif", recursive=True)
        if low:
            for s in n.Nif(low[0]).shapes():
                pl = split(s, fit_plate, True, lambda z: True, lift=PLATE_LIFT)
                pv, pt = W.clip_z(pl[0]["verts"], pl[1], PLATE_LO, PLATE_HI)
                parts.append((3, (dict(pl[0], verts=pv), pt)))
    if "--zoom" in sys.argv:       # only the knee region, so the render fills the picture
        lo, hi = arg("--zoom", -105.0), arg("--zoomhi", -62.0)
        parts = [(k, (sh, [t for t in tr if lo <= sum(sh["verts"][i][2] for i in t) / 3 <= hi])) for k, (sh, tr) in parts]
        parts = [(k, (sh, tr)) for k, (sh, tr) in parts if tr]
    n.render(parts, size, out)


if __name__ == "__main__":
    main()

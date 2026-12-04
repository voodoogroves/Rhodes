"""Placing Assaultron robot-frame pieces on a human body (vanilla female). Standard library only.

One function per limb takes a point in the robot part's model space and returns where it sits on
the body (the body's own skin space, as the Marine wetsuit and the vanilla body use). Left side
as written; the right side is the same through a mirror. Previews (exofull.py) and the model
writer (writeframe.py) both use this, so what you see is what is written. Game-derived output:
keep it out of every repo.
"""
import math


def sub(a, b): return [a[i] - b[i] for i in range(3)]
def add(a, b): return [a[i] + b[i] for i in range(3)]
def mul(a, k): return [a[i] * k for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def norm(a):
    l = math.sqrt(dot(a, a)) or 1
    return [x / l for x in a]


def interp(t, xs, ys):
    for i in range(len(xs) - 1):
        if t <= xs[i + 1] or i == len(xs) - 2:
            return ys[i] + (t - xs[i]) * (ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i])


def mirror(v):
    return [-v[0], v[1], v[2]]


# ---- legs: robot height -> human height, piecewise --------------------------
RZ = [-2.0, 12.0, 38.0, 73.0]         # robot: sole, ankle, knee, hip
HZ = [-121.0, -113.0, -83.0, -52.0]   # human: the same
AY = ([-2, 12, 26, 40, 73], [-4.0, -4.0, -6.0, -3.0, 0.0])    # robot leg axis (y) by height
RX, HX = -8.8, -9.3
SUIT_CLEAR = 0.6        # the outer leg hardware's standoff from the suit's true outer surface (owner: peek-through at the side of the thigh)
# the frame's foot as the fit first placed it (measured): middle (HX, 0.4), 13.1 wide, 23.4 long; it is fitted to the boot's size plus a margin,
# fully from this robot height down, blended into the shin hardware up to the second
FOOT_PIVOT, FOOT_FRAME, FOOT_MARGIN, FOOT_BLEND = (HX, 0.4), (13.1, 23.4), (1.30, 1.22), (8.0, 12.0)   # margin was (1.15, 1.10): sized up, owner
# ---- arms: one similarity transform from the robot's shoulder->wrist to the human's --------
S_R, W_R = [-13.0, -5.0, 111.0], [-38.0, -5.0, 84.0]
S_H, W_H = [-11.0, -1.0, -14.5], [-35.0, 5.0, -36.0]


def rot_to(a, b):
    a, b = norm(a), norm(b)
    v = cross(a, b); c = dot(a, b); s = math.sqrt(dot(v, v))
    if s < 1e-9:
        return lambda p: p
    k = norm(v); th = math.atan2(s, c)
    return lambda p: add(add(mul(p, math.cos(th)), mul(cross(k, p), math.sin(th))),
                         mul(k, dot(k, p) * (1 - math.cos(th))))


class Body:
    """A body mesh's vertices, and the fits that need its outline."""

    def __init__(self, verts, clear=0.8, tris=None):
        self.v = verts
        self.tris = tris or []         # the suit's triangles as coordinate triples, for the leg's true outer surface
        self.grid = None
        self.outer_cache = {}
        self.clear = clear
        self.cache = {}
        self.arm_rot = rot_to(sub(W_R, S_R), sub(W_H, S_H))
        self.arm_s = math.sqrt(dot(sub(W_H, S_H), sub(W_H, S_H)) / dot(sub(W_R, S_R), sub(W_R, S_R)))
        self.foot = self._boot()
        self.ax = norm(sub(W_H, S_H))
        self.arm_len = math.sqrt(dot(sub(W_H, S_H), sub(W_H, S_H)))

    def _boot(self):
        """The left boot in the body mesh (below z -113.5): its middle, which way it points (degrees counter-clockwise from straight
        ahead, seen from above), its length and width. Measured, so any outfit's boot is matched."""
        pts = [v for v in self.v if v[2] < -113.5 and -26 < v[0] < -3]
        if len(pts) < 20:
            return None
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        sxx = sum((p[0] - cx) ** 2 for p in pts) / len(pts)
        syy = sum((p[1] - cy) ** 2 for p in pts) / len(pts)
        sxy = sum((p[0] - cx) * (p[1] - cy) for p in pts) / len(pts)
        a = 0.5 * math.atan2(2 * sxy, sxx - syy)           # the long axis, from +x
        fx, fy = (math.cos(a), math.sin(a)) if math.sin(a) > 0 else (-math.cos(a), -math.sin(a))     # pointing forward
        return {"cx": cx, "cy": cy, "yaw": math.atan2(-fx, fy),
                "length": max(p[1] for p in pts) - min(p[1] for p in pts), "width": max(p[0] for p in pts) - min(p[0] for p in pts)}

    def outer_x(self, y, z):
        """The suit's outermost x on the left leg at (y, z): where its true surface is, which an oval does not follow."""
        key = (round(y * 4), round(z * 4))
        if key in self.outer_cache:
            return self.outer_cache[key]
        if self.grid is None:
            self.grid = {}
            for a, b, c in self.tris:
                if max(a[0], b[0], c[0]) > 2 or max(a[2], b[2], c[2]) > -45:
                    continue
                for iy in range(int(math.floor(min(a[1], b[1], c[1]))), int(math.floor(max(a[1], b[1], c[1]))) + 1):
                    for iz in range(int(math.floor(min(a[2], b[2], c[2]))), int(math.floor(max(a[2], b[2], c[2]))) + 1):
                        self.grid.setdefault((iy, iz), []).append((a, b, c))
        best = None
        for a, b, c in self.grid.get((int(math.floor(y)), int(math.floor(z))), []):
            d = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2])
            if abs(d) < 1e-9:
                continue
            u = ((y - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (z - a[2])) / d
            w = ((b[1] - a[1]) * (z - a[2]) - (y - a[1]) * (b[2] - a[2])) / d
            if u >= -1e-6 and w >= -1e-6 and u + w <= 1 + 1e-6:
                x = a[0] + u * (b[0] - a[0]) + w * (c[0] - a[0])
                if best is None or x < best:
                    best = x
        self.outer_cache[key] = best
        return best

    def rear_y(self, x, z):
        """The suit's rearmost y on the left leg at (x, z), for what must stay clear of the back of the calf."""
        key = ("rear", round(x * 4), round(z * 4))
        if key in self.outer_cache:
            return self.outer_cache[key]
        if getattr(self, "grid_rear", None) is None:
            self.grid_rear = {}
            for a, b, c in self.tris:
                if max(a[0], b[0], c[0]) > 2 or max(a[2], b[2], c[2]) > -45:
                    continue
                for ix in range(int(math.floor(min(a[0], b[0], c[0]))), int(math.floor(max(a[0], b[0], c[0]))) + 1):
                    for iz in range(int(math.floor(min(a[2], b[2], c[2]))), int(math.floor(max(a[2], b[2], c[2]))) + 1):
                        self.grid_rear.setdefault((ix, iz), []).append((a, b, c))
        best = None
        for a, b, c in self.grid_rear.get((int(math.floor(x)), int(math.floor(z))), []):
            d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
            if abs(d) < 1e-9:
                continue
            u = ((x - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (z - a[2])) / d
            w = ((b[0] - a[0]) * (z - a[2]) - (x - a[0]) * (b[2] - a[2])) / d
            if u >= -1e-6 and w >= -1e-6 and u + w <= 1 + 1e-6:
                y = a[1] + u * (b[1] - a[1]) + w * (c[1] - a[1])
                if best is None or y < best:
                    best = y
        self.outer_cache[key] = best
        return best

    # outlines, cached by quarter height
    def leg_slice(self, z):
        key = ("leg", round(z * 4))
        if key not in self.cache:
            L = [v for v in self.v if abs(v[2] - z) < 3.5 and -26 < v[0] < -3.0]
            if not L:
                r = (HX, 0.0, 5.0, 5.0)
            else:
                xs = [v[0] for v in L]; ys = [v[1] for v in L]
                r = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2,
                     (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2)
            self.cache[key] = r
        return self.cache[key]

    def torso_slice(self, z):
        key = ("torso", round(z * 4))
        if key not in self.cache:
            L = [v for v in self.v if abs(v[2] - z) < 3.0 and abs(v[0]) < 12.5 and z < -14]
            if not L:
                r = (0.0, 0.0, 11.0, 9.0)
            else:
                xs = [v[0] for v in L]; ys = [v[1] for v in L]
                r = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2,
                     (max(xs) - min(xs)) / 2, (max(ys) - min(ys)) / 2)
            self.cache[key] = r
        return self.cache[key]

    def leg(self, v, suit_push=False):
        x, y, z = v
        s = interp(z, RZ, HZ)
        g = 0.85 if z < RZ[1] else 0.8
        px = HX + (x - RX) * g
        py = (y - interp(z, AY[0], AY[1])) * g
        if self.foot and z < FOOT_BLEND[1]:
            # the foot pieces sit on the boot, not on the leg's axis: scaled to it, turned the way it points, moved to its middle
            w = max(0.0, min(1.0, (FOOT_BLEND[1] - z) / (FOOT_BLEND[1] - FOOT_BLEND[0])))
            b = self.foot
            lx, ly = (px - FOOT_PIVOT[0]) * b["width"] / FOOT_FRAME[0] * FOOT_MARGIN[0], (py - FOOT_PIVOT[1]) * b["length"] / FOOT_FRAME[1] * FOOT_MARGIN[1]
            c, s_ = math.cos(b["yaw"]), math.sin(b["yaw"])
            fx, fy = b["cx"] + lx * c - ly * s_, b["cy"] + lx * s_ + ly * c
            px, py = px + (fx - px) * w, py + (fy - py) * w
        cx, cy, rx, ry = self.leg_slice(s)
        c = getattr(self, "leg_clear", self.clear)       # legs may stand further off than the rest (owner: the leg pieces sat in the leg)
        ex, ey = (px - cx) / (rx + c), (py - cy) / (ry + c)
        d = math.hypot(ex, ey)
        if d < 1.0 and z > RZ[1]:
            if d < 1e-6:
                ex, ey, d = 1.0, 0.0, 1.0
            px, py = cx + ex / d * (rx + c), cy + ey / d * (ry + c)
        if suit_push and z > RZ[1] and self.tris and px < cx:
            # the outer half: stand off the suit's true surface, not only the oval round it (the thigh bulges past the oval at the side)
            sx = self.outer_x(py, s)
            if sx is not None and px > sx - SUIT_CLEAR:
                px = sx - SUIT_CLEAR
        return [px, py, s]

    def arm(self, v):
        """-> (point, t) with t = how far along the arm, 0 shoulder to 1 wrist."""
        p = add(S_H, self.arm_rot(mul(sub(v, S_R), self.arm_s)))
        q = sub(p, S_H)
        t = dot(q, self.ax) / self.arm_len
        foot = add(S_H, mul(self.ax, dot(q, self.ax)))
        d = sub(p, foot)
        dl = math.sqrt(dot(d, d))
        r = 5.2 - 1.8 * max(0.0, min(1.0, t)) + self.clear
        if dl < r and 0.0 <= t <= 1.0:
            d = norm(d) if dl > 1e-6 else [0, 1.0, 0]
            p = add(foot, mul(d, r))
        return p, t

    def chest(self, v, spin, scale, at):
        x, y, z = v
        if spin:
            x, y = -x, -y
        p = [at[0] + x * scale[0], at[1] + y * scale[1], at[2] + z * scale[2]]
        cx, cy, rx, ry = self.torso_slice(min(p[2], -15))
        c = self.clear
        ex, ey = (p[0] - cx) / (rx + c), (p[1] - cy) / (ry + c)
        d = math.hypot(ex, ey)
        if d < 1.0 and -46 < p[2] < -14:
            if d < 1e-6:
                ex, ey, d = 0.0, 1.0, 1.0
            p[0], p[1] = cx + ex / d * (rx + c), cy + ey / d * (ry + c)
        return p


FRONT = (True, (0.9, 0.5, 0.8), (0, 1.0, -26.0))
REAR = (False, (0.7, 0.7, 0.7), (0, -4.0, -27.0))

# ---- head (in the head model's own space), widened so a head fits inside ----------------
HEAD_R = (0.0, 0.2, 124.0)      # middle of the frame's side rails
HEAD_H = (0.0, 3.3, -1.5)       # middle of the human head
HEAD_S = (1.9, 0.9, 1.2)
ROUND = {7: (1.0, 1.0, 1.0), 11: (1.3, 1.3, 1.3)}   # round parts other than the motor (the side tank was 1.3: smaller, owner 2026-12-02)
# The side tank (7), its connector (11) and the hose under it (8) sit on the back plate's left end: they are placed with this lateral
# factor, not the frame's 1.9, so they stay joined to the motor and the plate instead of hanging out in space (owner).
LEFT_GROUP, LEFT_X = (7, 8, 11), 1.09
MOTOR_PART = 1
MOTOR = (1.15, 0.7, 1.15)       # the motor: across, along its length, across (owner: smaller, out of the head)
MOTOR_HALF = 9.95               # half its length in the robot's model (y -19.0 .. 0.9)
MOTOR_FRONT = -4.0              # where its front end stops: behind the back of the head
PLATE_PART = 9                  # the solid front plate: left out
OLD_MOTOR_Y = 3.3 + (-9.05 - 0.2) * 0.9 - 3.0      # where the first build centred the motor
REAR_SHIFT = (MOTOR_FRONT - MOTOR_HALF * MOTOR[1]) - OLD_MOTOR_Y     # how far back the motor moved (negative)


def head_frame(v):
    return [HEAD_H[a] + (v[a] - HEAD_R[a]) * HEAD_S[a] for a in range(3)]


def head_part(k, mid):
    """Placement for one loose part of the head frame, by its number (nifpreview's order, largest first):
    the motor smaller and set behind the head; the parts on its side of the head (hoses, mount, tank)
    move back with it; the side rails and their bolts stretch at the back end to reach it."""
    if k == MOTOR_PART:
        to = head_frame(mid)
        to[1] = MOTOR_FRONT - MOTOR_HALF * MOTOR[1]
        return lambda v: [to[a] + (v[a] - mid[a]) * MOTOR[a] for a in range(3)]
    if k in ROUND:
        to = head_frame(mid)
        if k in LEFT_GROUP:
            to[0] = HEAD_H[0] + (mid[0] - HEAD_R[0]) * LEFT_X
        to[1] += REAR_SHIFT
        r = ROUND[k]
        return lambda v: [to[a] + (v[a] - mid[a]) * r[a] for a in range(3)]
    if k in LEFT_GROUP:                      # the hose under the tank
        def hose(v):
            p = head_frame(v)
            p[0] = HEAD_H[0] + (v[0] - HEAD_R[0]) * LEFT_X
            p[1] += REAR_SHIFT
            return p
        return hose
    if mid[1] < -5.0:
        return lambda v: [c + (REAR_SHIFT if a == 1 else 0) for a, c in enumerate(head_frame(v))]
    def stretched(v):
        p = head_frame(v)
        p[1] += REAR_SHIFT * max(0.0, min(1.0, (-4.0 - v[1]) / 5.0))
        return p
    return stretched


# ---- the chest unit's two tilted rings, levelled into a belt (owner: "more like a belt or girdle") --------
RING_HEIGHTS = {6: -44.3, 7: -36.0}      # part number -> height of the band's middle: hips, then waist
RING_CLEAR = 2.8
YELLOW_SPOT, YELLOW_PER_UNIT = (0.40, 0.962), 0.004     # the weathered yellow panel along the robot kit texture's bottom edge (brown wear; the old spot, 0.42 0.85, was nearly flat)


def ring_fn(points, body, z):
    """Level a ring tilted about the x axis and fit it round the waist at height z. The tilt is found as the
    direction in which the ring is thinnest."""
    c = [sum(p[a] for p in points) / len(points) for a in range(3)]
    best = None
    for deg in range(-89, 90):
        ph = math.radians(deg)
        ts = [(p[1] - c[1]) * math.sin(ph) + (p[2] - c[2]) * math.cos(ph) for p in points]
        m = sum(ts) / len(ts)
        var = sum((t - m) ** 2 for t in ts) / len(ts)
        if best is None or var < best[0]:
            best = (var, ph)
    ph = best[1]
    cs, sn = math.cos(ph), math.sin(ph)
    level = lambda p: ((p[0] - c[0]), (p[1] - c[1]) * cs - (p[2] - c[2]) * sn, (p[1] - c[1]) * sn + (p[2] - c[2]) * cs)
    flat = [level(p) for p in points]
    hx = max(abs(p[0]) for p in flat)
    hy = max(abs(p[1]) for p in flat)
    cx, cy, rx, ry = body.torso_slice(z)
    sx, sy = (rx + RING_CLEAR) / hx, (ry + RING_CLEAR) / hy

    def fn(v):
        dx, dy, dz = level(v)
        return [cx + dx * sx, cy + dy * sy, z + dz]
    return fn


def jacobian(fn, v, h=0.05):
    """Columns of d(fn)/d(v), by central differences."""
    cols = []
    for a in range(3):
        hi = list(v); lo = list(v)
        hi[a] += h; lo[a] -= h
        cols.append([c / (2 * h) for c in sub(fn(hi), fn(lo))])
    return cols

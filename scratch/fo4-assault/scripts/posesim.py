#!/usr/bin/env python3
"""Pose simulation (pictures only): bend the left arm chain of the built Assault models the way the animation does, to see where parts separate.
  python3 -I posesim.py OUT.png [--collar-deg 20] [--arm-deg 100] [--elbow-deg 100] [--housing chest|collar] [--size 420]
Bones are rotated about their own origins (read from the skin data), each carrying its children: Chest > Collarbone > UpperArm > ForeArm1 > ... A part
follows the weighted mix of its bones' motion. Rotation axes: forward raise is about x, the collarbone swings about z and y. This is a check, not the
game's animation: it shows relative motion between parts, which is what a gap is. Game-derived output: keep it out of every repo."""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n  # noqa: E402
import fitlib as F  # noqa: E402
import writebody as WB  # noqa: E402

X = os.path.expanduser("~/Games/assault-build/")
PARENT = {"LArm_UpperArm_skin": "LArm_Collarbone_skin", "LArm_UpperTwist1_skin": "LArm_UpperArm_skin", "LArm_UpperTwist2_skin": "LArm_UpperArm_skin",
          "LArm_ForeArm1_skin": "LArm_UpperArm_skin", "LArm_ForeArm1": "LArm_UpperArm_skin", "LArm_ForeArm2_skin": "LArm_ForeArm1_skin",
          "LArm_ForeArm3_skin": "LArm_ForeArm2_skin", "LArm_Hand": "LArm_ForeArm3_skin"}


def arg(name, default, cast=float):
    return cast(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def rot(axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    if axis == "x":
        return lambda p: [p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c]
    if axis == "y":
        return lambda p: [p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c]
    return lambda p: [p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2]]


def main():
    out, size = sys.argv[1], arg("--size", 420, int)
    collar, arm, elbow = arg("--collar-deg", 20.0), arg("--arm-deg", 100.0), arg("--elbow-deg", 100.0)
    housing = sys.argv[sys.argv.index("--housing") + 1] if "--housing" in sys.argv else "chest"
    body = n.Nif(X + "extracted/wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif")
    origin = WB.joint_origins(body)
    # the pose: the collarbone lifts and swings forward, the arm raises forward, the elbow folds up
    pose = {"LArm_Collarbone_skin": [rot("z", -collar * 0.6), rot("y", collar * 0.5)], "LArm_UpperArm_skin": [rot("x", arm)],
            "LArm_ForeArm1_skin": [rot("x", elbow)], "LArm_ForeArm1": [rot("x", elbow)]}

    def move(bone, p):
        """Where bone's motion takes a point of skin space p."""
        for r in reversed(pose.get(bone, [])):
            o = origin[bone]
            p = F.add(r(F.sub(p, o)), o)
        parent = PARENT.get(bone)
        return move(parent, p) if parent else p

    A = X + "Assault/Meshes/Assault/Armor/"
    parts = []
    col = {"AssaultChassisTorso": 1, "AssaultChassisLegs": 1, "AssaultChassisArms": 2, "AssaultChassisSleeves": 3, "AssaultChassisCollar": 4}
    files = [("AssaultChassis.nif", col), ("AssaultPlateChest.nif", None), ("AssaultPlateArmLeft.nif", None), ("AssaultPlateArmRight.nif", None)]
    for f, names in files:
        for s in n.Nif(A + f).shapes():
            bones = s["bones"]
            posed = []
            for v, w in zip(s["verts"], s["weights"]):
                ws = [(bones[b], x) for b, x in w]
                is_housing = "Arms" in s["name"] and v[0] < -9 and v[2] > -22 and any(b in ("Chest_skin", "LArm_Collarbone_skin") for b, _ in ws)
                if is_housing and housing == "collar":      # test: the housing on the collarbone, not the chest
                    ws = [("LArm_Collarbone_skin" if b == "Chest_skin" else b, x) for b, x in ws]
                elif is_housing and housing.startswith("scale"):    # test: scale the collarbone's share of the as-built weights (scale0.5 = half)
                    k = float(housing[5:])
                    moved = sum(x for b, x in ws if b == "LArm_Collarbone_skin") * (1 - k)
                    ws = [(b, x * (k if b == "LArm_Collarbone_skin" else 1.0)) for b, x in ws] + [("Chest_skin", moved)]
                elif is_housing and housing == "blend":     # a soft shoulder: next to the body it follows the chest, out toward the arm the collarbone
                    k = max(0.0, min(1.0, (abs(v[0]) - 10.0) / 10.0))
                    k = k * k * (3 - 2 * k)
                    ws = [x for b, w in ws for x in ((("Chest_skin", w * (1 - k)), ("LArm_Collarbone_skin", w * k)) if b == "Chest_skin" else ((b, w),))]
                tot = sum(x for _, x in ws) or 1.0
                q = [0.0, 0.0, 0.0]
                for b, x in ws:
                    q = F.add(q, F.mul(move(b, v), x / tot))
                posed.append(q)
            sh = dict(s, verts=posed)
            c = 5 if f != "AssaultChassis.nif" else names.get(s["name"], 10)
            parts.append((c, (sh, [tuple(t) for t in s["tris"]])))
    crop = "--crop" in sys.argv       # only the left shoulder and arm, so the picture is large
    sel = (lambda sh, tr: [t for t in tr if sum(sh["verts"][i][2] for i in t) / 3 > -35 and sum(sh["verts"][i][0] for i in t) / 3 < -4]) if crop else \
          (lambda sh, tr: [t for t in tr if sum(sh["verts"][i][2] for i in t) / 3 > -48])
    parts = [(k, (sh, sel(sh, tr))) for k, (sh, tr) in parts]
    parts = [p for p in parts if p[1][1]]
    n.render(parts, size, out, cull=True)
    print("posed: collarbone %.0f, arm %.0f, elbow %.0f, housing on %s" % (collar, arm, elbow, housing))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Write the Hydraulic frame on the robot body (experiment, 2026-12-03). Standard library.

  python3 -I writehydra.py EXTRACTED OUTDIR

The Automatron Hydraulic parts (assaultronconstruction*armor_10) are skinned to the same robot skeleton as the robot body. Each is mapped into the body's assembled
space through a bone they share (hydraplace.py; checked to 0.00 units against the factory plates), then given the body's shift; the arm pieces then follow the arm fit
(writebody.arm_fit) so they ride on the fitted arm. Weights are the robot's, mapped to the human bones as for the body. Five models on the Marine wetsuit container:
chest (front, rear, waist), left and right arm, left and right leg. Head and hands are left out. Game-derived output: keep it out of every repo."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n  # noqa: E402
import fitlib as F  # noqa: E402
import writeframe as WF  # noqa: E402
import writelegs as WL  # noqa: E402
import writebody as WB  # noqa: E402
import hydraplace as H  # noqa: E402

MODELS = (("AssaultHydraChest", ("frontarmor", "reararmor", "waistarmor")), ("AssaultHydraArmLeft", ("armleftarmor",)),
          ("AssaultHydraArmRight", ("armrightarmor",)), ("AssaultHydraLegLeft", ("leftlegarmor",)), ("AssaultHydraLegRight", ("rightlegarmor",)))


LEG_AXIS_X = 9.3            # the leg's middle line, as the leg fit has it (fitlib.HX)
HIP_KEEP = 1.0              # how much of the hardware's distance from that line stays at hip and thigh height (1.0 = none pulled in)
HIP_FROM, HIP_TO, HIP_FADE = -42.0, -105.0, 6.0     # the pull-in runs from here down to there, fading over this many units at each end


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def pull_in(p):
    """The Hydraulic leg hardware (hip motor disc, rails, hoses) pulled toward the leg's line at hip and thigh height. The human arm hangs straight down at the
    side, the Assaultron's is held out, and at rest the hand passed through the disc (owner, 2026-12-03). Distance from the line is scaled by HIP_KEEP,
    fading to nothing above and below."""
    side = -1.0 if p[0] < 0 else 1.0
    d = abs(p[0]) - LEG_AXIS_X
    if d <= 0:
        return p
    w = smooth((HIP_FROM - p[2]) / HIP_FADE) * smooth((p[2] - HIP_TO) / HIP_FADE)
    return [side * (LEG_AXIS_X + d * (1.0 - (1.0 - HIP_KEEP) * w)), p[1], p[2]]


def main():
    root, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    body_nif = n.Nif(os.path.join(root, "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif"))
    bi = WL.skin_index(body_nif)
    bases = H.bases()
    left_arm, _ = WB.arm_fit(root, body_nif)
    right_arm = lambda v: (F.mirror(left_arm(F.mirror(v))[0]), 0)
    for model, parts in MODELS:
        items = []
        for k, nm in enumerate(parts):
            path = H.ROBOT + "assaultronconstruction%s_10.nif" % nm
            pn = n.Nif(path)
            f_ass, shared, spread = H.to_assembled(pn, bases)

            def plan(kk, mid, tris, pts=None, nm=nm, f_ass=f_ass):
                if nm == "armleftarmor":
                    return (lambda v: left_arm(f_ass(v))), None
                if nm == "armrightarmor":
                    return (lambda v: right_arm(f_ass(v))), None
                return (lambda v: ([f_ass(v)[0], f_ass(v)[1], f_ass(v)[2] * WB.ZS + WB.ZT], 0)), None

            v, t, sh = WF.build_geometry([(path, plan)], bi)
            if "Leg" in model:
                v = [(pull_in(list(vv[0])),) + tuple(vv[1:]) for vv in v]
            t, turned = WF.fix_winding(v, t)
            print("  %s / %s: %d vertices, %d triangles (via %s, turned %d round)" % (model, nm, len(v), len(t), shared[0], turned))
            items.append({"kind": "frame", "name": "%sShape%d" % (model, k), "vertices": v, "tris": t, "shader_from": sh})
        WF.write_piece(body_nif, items, model, os.path.join(outdir, model + ".nif"))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Placed size of every Wasteland plate option per slot: x (width, side), y (depth: negative is behind), z (height). Same placement as the frames."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n, writebody as WB, hydraplace as H, writehydra as W
root = os.path.expanduser("~/Games/assault-build/extracted")
body_nif = n.Nif(os.path.join(root, "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif"))
bases = H.bases(); left_arm, _ = WB.arm_fit(root, body_nif)
# the chassis for reference
chs = n.Nif(os.path.expanduser("~/Games/assault-build/Assault/Meshes/Assault/Armor/AssaultChassis.nif"))
pts = [v for s in chs.shapes() for v in s["verts"]]
print("chassis  x %.0f..%.0f  y %.0f..%.0f  z %.0f..%.0f" % tuple(f(p[a] for p in pts) for a in range(3) for f in (min, max)))
for slot in sys.argv[1:]:
    for tier in ("01","02","03","04","05","06","07","08","09","10"):
        path = W.part_path(slot, "w" + tier)
        if not os.path.exists(path): continue
        pn = n.Nif(path); f_ass, shared, spread = H.to_assembled(pn, bases)
        place = (lambda v: left_arm(f_ass(v))[0]) if slot == "armleftarmor" else (lambda v: [f_ass(v)[0], f_ass(v)[1], f_ass(v)[2] * WB.ZS + WB.ZT])
        P = [place(v) for s in pn.shapes() for v in s["verts"]]
        tris = sum(len(s["tris"]) for s in pn.shapes())
        print("%-13s %s  x %5.0f..%-4.0f  y %5.0f..%-4.0f  z %5.0f..%-4.0f  %5d tris" % (slot, tier, min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P), min(p[2] for p in P), max(p[2] for p in P), tris))

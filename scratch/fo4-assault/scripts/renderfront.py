#!/usr/bin/env python3
"""A Wasteland front plate on the chassis, placed as the frames place it. python3 -I renderfront.py OUTDIR TIER [TIER...]. Pictures only; keep out of every repo."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n, writebody as WB, hydraplace as H, writehydra as W
bases = H.bases()
chassis = os.path.expanduser("~/Games/assault-build/Assault/Meshes/Assault/Armor/AssaultChassis.nif")
for tier in sys.argv[2:]:
    parts = [(10, (s, [tuple(t) for t in s["tris"]])) for s in n.Nif(chassis).shapes()]
    pn = n.Nif(W.part_path("frontarmor", "w" + tier)); f, shared, _ = H.to_assembled(pn, bases)
    for s in pn.shapes():
        s = dict(s); s["verts"] = [(f(v)[0], f(v)[1], f(v)[2] * WB.ZS + WB.ZT) for v in s["verts"]]
        parts.append((1, (s, [tuple(t) for t in s["tris"]])))
    n.render(parts, 420, os.path.join(sys.argv[1], "front_%s.png" % tier))

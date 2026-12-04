#!/usr/bin/env python3
"""The Assaultron's storage (satchel) plates on the chassis, placed as the frames place parts (shared bone, then the body's shift). Pictures only; keep out of every repo.
  python3 -I renderstorage.py OUTDIR"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n, writebody as WB, hydraplace as H
bases = H.bases()
ROOT = os.path.expanduser("~/Games/assault-build/extracted/satchel/meshes/actors/dlc01/robot/parts/assaultron/")
chassis = os.path.expanduser("~/Games/assault-build/Assault/Meshes/Assault/Armor/AssaultChassis.nif")
SETS = {"factory": ["frontsatchelarmorassaultron10", "rearsatchelarmorassaultron10", "assaultronsatchelwaistarmor_01"],
        "warmonger": ["assaultronsatchelwastelandfrontarmor10", "assaultronsatchelwastelandreararmor10", "assaultronsatchelwastelandwaistarmor_01"]}
for label, files in SETS.items():
    parts = [(10, (s, [tuple(t) for t in s["tris"]])) for s in n.Nif(chassis).shapes()]
    for k, f in enumerate(files, 1):
        pn = n.Nif(ROOT + f + ".nif")
        fn, shared, spread = H.to_assembled(pn, bases)
        sh = list(pn.shapes())
        pts = 0
        for s in sh:
            s = dict(s); s["verts"] = [(fn(v)[0], fn(v)[1], fn(v)[2] * WB.ZS + WB.ZT) for v in s["verts"]]
            pts += len(s["verts"]); parts.append((k, (s, [tuple(t) for t in s["tris"]])))
        ys = [v[1] for _, (s, _) in parts[-len(sh):] for v in s["verts"]]
        print("%-9s %-40s %d shape(s), %4d vertices, via %-12s, depth y %.0f..%.0f" % (label, f, len(sh), pts, shared[0], min(ys), max(ys)))
    n.render(parts, 700, os.path.join(sys.argv[1], "storage_%s.png" % label))

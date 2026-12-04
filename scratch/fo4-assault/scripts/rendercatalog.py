#!/usr/bin/env python3
"""Catalog of the Wasteland plate options for one slot, placed as the frames place them, side by side (a chassis first for scale).
  python3 -I rendercatalog.py OUT.png SLOT [--size 600]     SLOT: frontarmor reararmor armleftarmor leftlegarmor ...
Pictures only; keep out of every repo."""
import glob, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n
import fitlib as F
import writelegs as WL
import writebody as WB
import hydraplace as H
import writehydra as W

def main():
    out, slot = sys.argv[1], sys.argv[2]
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 600
    root = os.path.expanduser("~/Games/assault-build/extracted")
    body_nif = n.Nif(os.path.join(root, "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif"))
    bases = H.bases()
    left_arm, _ = WB.arm_fit(root, body_nif)
    parts = []
    chassis = os.path.expanduser("~/Games/assault-build/Assault/Meshes/Assault/Armor/AssaultChassis.nif")
    step, k = 75.0, 0
    for s in n.Nif(chassis).shapes():
        s = dict(s); s["verts"] = [(v[0] - step, v[1], v[2]) for v in s["verts"]]
        parts.append((10, (s, [tuple(t) for t in s["tris"]])))
    for tier in ("01", "02", "03", "04", "05", "06", "07", "08", "09", "10"):
        path = W.part_path(slot, "w" + tier)
        if not os.path.exists(path):
            continue
        pn = n.Nif(path)
        f_ass, shared, spread = H.to_assembled(pn, bases)
        if slot == "armleftarmor":
            place = lambda v: left_arm(f_ass(v))[0]
        else:
            place = lambda v: [f_ass(v)[0], f_ass(v)[1], f_ass(v)[2] * WB.ZS + WB.ZT]
        for s in pn.shapes():
            s = dict(s); s["verts"] = [tuple(place(v)[:3]) for v in s["verts"]]
            s["verts"] = [(v[0] + k * step, v[1], v[2]) for v in s["verts"]]
            parts.append((k % 6 + 1, (s, [tuple(t) for t in s["tris"]])))
        print(slot, tier, "at slot", k, "via", shared[0]); k += 1
    n.render(parts, size, out)

main()

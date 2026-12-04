#!/usr/bin/env python3
"""Wasteland plate tiers on the robot body, one picture per tier: python3 -I rendertiers.py OUTDIR NN [NN ...]. Pictures only; keep out of every repo."""
import glob, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n
import mockup_warmonger as M

def main():
    out = sys.argv[1]
    body = os.path.expanduser("~/Games/assault-build/Assault/Meshes/Assault/Armor/AssaultChassis.nif")
    for tier in sys.argv[2:]:
        parts = [(10, (s, [tuple(t) for t in s["tris"]])) for s in n.Nif(body).shapes()]
        num, have = 1, []
        for k, pat in M.PARTS.items():
            if k in ("waist",): continue
            f = [p for p in glob.glob("/home/deck/Games/assault-build/extracted/wasteland-all/**/assaultronwasteland" + pat + tier + ".nif", recursive=True)]
            if not f: continue
            have.append(k)
            for s in n.Nif(f[0]).shapes():
                s = dict(s); s["verts"] = [M.place(v, k == "rear") for v in s["verts"]]
                parts.append((num, (s, [tuple(t) for t in s["tris"]])))
            num += 1
        print(tier, have)
        n.render(parts, 420, os.path.join(out, "wasteland_%s.png" % tier))

main()

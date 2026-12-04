#!/usr/bin/env python3
"""Any model on the chassis, in its own space (armor made for the player body shares the wetsuit's skin space). python3 -I renderpart.py OUT.png MODEL.nif [--size N]"""
import os, sys
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n
size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 500
parts = [(10, (s, [tuple(t) for t in s["tris"]])) for s in n.Nif(os.path.expanduser("~/Games/assault-build/Assault/Meshes/Assault/Armor/AssaultChassis.nif")).shapes()]
for k, s in enumerate(n.Nif(sys.argv[2]).shapes(), 1):
    parts.append((k, (s, [tuple(t) for t in s["tris"]])))
    print(k, len(s["verts"]), "vertices")
n.render(parts, size, sys.argv[1])

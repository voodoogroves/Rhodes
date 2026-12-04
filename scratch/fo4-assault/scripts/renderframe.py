#!/usr/bin/env python3
"""Picture of a frame as built: the chassis (body) plus the tier's models, from a build folder.
  python3 -I renderframe.py MODELDIR PREFIX OUT.png [--size 420] [--no-body]
Game-derived output: keep pictures out of every repo."""
import glob, os, sys
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n

def main():
    d, prefix, out = sys.argv[1:4]
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 420
    files = sorted(glob.glob(os.path.join(d, prefix + "*.nif")))
    parts, num = [], 1
    if "--no-body" not in sys.argv:
        body = os.path.expanduser("~/Games/assault-build/Assault/Meshes/Assault/Armor/AssaultChassis.nif")
        for s in n.Nif(body).shapes():
            parts.append((10, (s, [tuple(t) for t in s["tris"]])))
    for f in files:
        for s in n.Nif(f).shapes():
            parts.append((num, (s, [tuple(t) for t in s["tris"]])))
        num += 1
    n.render(parts, size, out)

if __name__ == "__main__":
    main()

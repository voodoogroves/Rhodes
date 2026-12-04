#!/usr/bin/env python3
"""Mockup: Warmonger plates on the vault suit body, as pictures only (nothing is written to a model).
  python3 -I mockup_warmonger.py OUT.png front rear [arms] [legs]  [--size 420]
Robot parts are in the Assaultron's own space (feet 0, neck 112), the body in skin space (feet -121.5):
same height within 2 percent, so the first placement is a plain shift and 1.015 scale on z.
Game-derived output: keep pictures and models out of every repo."""
import glob, os, sys
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n

X = os.path.expanduser("~/Games/assault-build/extracted/")
ZS, ZT = 1.015, -120.6          # robot z -> body z
TIER = "10"         # --tier NN: 10 Warmonger, 09 Merciless ... 01 Primal (see Alexandria fo4-parts-index)
PARTS = {"front": "frontarmor_", "rear": "reararmor_", "armleft": "armleftarmor_", "armright": "armrightarmor_",
         "legleft": "leftlegarmor_", "legright": "rightlegarmor_", "waist": "waistarmor_"}


SQUASH = None       # (shift, scale) for the rear plate: depth scaled about its front edge (y -3.1), then moved forward


BASE = {"front": "dlc01_torsoassaultron", "legleft": "dlc01_legsassaultron", "armleft": "dlc01_armleftassaultron", "armright": "dlc01_armrightassaultron"}   # the robot's own body
FACTORY = {"front": "frontarmorassaultron", "rear": "reararmorassaultron", "armleft": "armleftassaultronarmor",
           "armright": "armrightassaultronarmor", "legleft": "legleftarmorassaultronupper", "legright": "legrightarmorassaultronupper"}


def find(name):
    """A game model by file name, in the Warmonger folder or the stealth-dominator folder of the extracted meshes."""
    return [f for d in ("warmonger", "stealth-dominator") for f in glob.glob(X + d + "/**/" + name, recursive=True)]


def place(v, rear=False):
    y = v[1]
    if rear and SQUASH:
        y = -3.1 + (y + 3.1) * SQUASH[1] + SQUASH[0]
    return (v[0], y, v[2] * ZS + ZT)


def main():
    global SQUASH, TIER
    if "--tier" in sys.argv:
        i = sys.argv.index("--tier"); TIER = sys.argv[i + 1]; del sys.argv[i:i + 2]
    if "--squash" in sys.argv:
        i = sys.argv.index("--squash"); SQUASH = (float(sys.argv[i + 1]), float(sys.argv[i + 2]))
        del sys.argv[i:i + 3]
    out, names = sys.argv[1], [a for a in sys.argv[2:] if not a.startswith("--")]
    size = int(sys.argv[sys.argv.index("--size") + 1]) if "--size" in sys.argv else 420
    names = [a for a in names if a != str(size)]
    if "arms" in names: names += ["armleft", "armright"]
    if "legs" in names: names += ["legleft", "legright"]
    body = n.Nif(X + "wet/meshes/dlc03/armor/combatunderarmor/foutfit.nif")
    parts = []
    s = max(body.shapes(), key=lambda q: len(q["verts"]))
    if "--no-body" not in sys.argv:
        parts.append((10, (s, [tuple(t) for t in s["tris"]])))
    num = 1
    for k in names:
        if k in PARTS:
            f = (find(BASE.get(k, "none") + ".nif") if TIER == "base"
                 else find(FACTORY[k] + ".nif") if TIER == "factory"
                 else find("assaultronwasteland" + PARTS[k] + TIER + ".nif"))
            if not f:
                print("no file for", k, TIER); continue
            for s in n.Nif(f[0]).shapes():
                s = dict(s); s["verts"] = [place(v, k == "rear") for v in s["verts"]]
                parts.append((num, (s, [tuple(t) for t in s["tris"]])))
            num += 1
    n.render(parts, size, out)


if __name__ == "__main__":
    main()

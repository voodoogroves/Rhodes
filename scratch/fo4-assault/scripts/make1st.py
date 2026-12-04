#!/usr/bin/env python3
"""First-person arm models (owner, 2026-12-04): the game shows an armor's arm model at the camera when you swing or block, and uses `<name>_1st.nif` beside it when there is one.
Voltaic's shoulder hose arches over the camera and the Warmonger's shoulder plates fill most of the screen on a swing, so these copies drop those parts (the originals are untouched).

  python3 -I make1st.py MODDIR

Uses Rhodes/scripts/nif/trimparts.py (collapses the triangles of the parts not kept; layout unchanged). Part numbers are the ones `nifpreview.py info` prints. Output is game-derived: keep it out of every repo."""
import os
import subprocess
import sys

NIF = os.path.expanduser("~/Repos/Rhodes/scripts/nif")
# The first-person rule (owner, 2026-12-04: Warmonger's power attacks, Grim's block, Merciless' normal swing and Voltaic's wires all had pieces in the camera): keep only parts that are
# skinned mostly to the forearm or hand, drop everything on the shoulder and upper arm. A left arm that is all upper arm becomes empty. Hydraulic and Actuated stay as they were.
MODELS = [kit + side for kit in ("AssaultVoltaicArm", "AssaultRough10Arm", "AssaultRough09Arm", "AssaultRaiderArm", "AssaultFuryArm", "AssaultDevilArm", "AssaultGorgonArm")
          for side in ("Left", "Right")]


def parts(path):
    """[(part number, forearm or hand share of its weights)] from nifpreview's info."""
    out = subprocess.run([sys.executable, "-I", os.path.join(NIF, "nifpreview.py"), "info", path], capture_output=True, text=True, check=True).stdout
    result, number = [], 0
    for line in out.splitlines():
        if line.startswith("part "):
            number = int(line.split()[1])
        elif line.strip().startswith("bones:"):
            share = 0.0
            for item in line.split("bones:")[1].split(","):
                name, pct = item.split()
                if "ForeArm" in name or "Hand" in name:
                    share += float(pct.rstrip("%"))
            result.append((number, share))
    return result


def main():
    folder = os.path.join(sys.argv[1], "Meshes/Assault/Armor")
    for name in MODELS:
        src = os.path.join(folder, name + ".nif")
        if not os.path.exists(src):
            continue
        info = parts(src)
        keep = [i for i, share in info if share >= 50.0]
        dst = os.path.join(folder, name + "_1st.nif")
        if not keep:                                   # nothing near the forearm: an empty arm in first person (the trimmer needs one part: keep the smallest)
            keep = [info[-1][0]]               # parts are listed biggest first: the last is the smallest
            print("  %s: no forearm parts" % name)
        subprocess.run([sys.executable, "-I", os.path.join(NIF, "trimparts.py"), src, dst, "--keep", ",".join(str(i) for i in keep)], check=True, capture_output=True)
        print("  %s_1st.nif: %d of %d parts kept" % (name, len(keep), len(info)))


if __name__ == "__main__":
    main()

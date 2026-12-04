#!/usr/bin/env python3
"""First-person arm models (owner, 2026-12-04): the game shows an armor's arm model at the camera when you swing or block, and uses `<name>_1st.nif` beside it when there is one.
Voltaic's shoulder hose arches over the camera and the Warmonger's shoulder plates fill most of the screen on a swing, so these copies drop those parts (the originals are untouched).

  python3 -I make1st.py MODDIR

Uses Rhodes/scripts/nif/trimparts.py (collapses the triangles of the parts not kept; layout unchanged). Part numbers are the ones `nifpreview.py info` prints. Output is game-derived: keep it out of every repo."""
import os
import subprocess
import sys

NIF = os.path.expanduser("~/Repos/Rhodes/scripts/nif")
# model -> part numbers dropped in first person
DROP = {"AssaultVoltaicArmRight": {1, 2, 8, 9, 18, 19, 21, 22, 29, 30}, "AssaultVoltaicArmLeft": {1, 2, 8, 9, 18, 19, 21, 22, 29, 30},       # the hose over the shoulder, its end caps and glow copies
        "AssaultRough10ArmLeft": {2, 4}, "AssaultRough10ArmRight": {2, 4}}                                                                      # the Warmonger's big shoulder plates


def part_count(path):
    out = subprocess.run([sys.executable, "-I", os.path.join(NIF, "nifpreview.py"), "info", path], capture_output=True, text=True, check=True).stdout
    return sum(1 for line in out.splitlines() if line.startswith("part "))


def main():
    folder = os.path.join(sys.argv[1], "Meshes/Assault/Armor")
    for name, drop in DROP.items():
        src = os.path.join(folder, name + ".nif")
        n = part_count(src)
        keep = ",".join(str(i) for i in range(1, n + 1) if i not in drop)
        subprocess.run([sys.executable, "-I", os.path.join(NIF, "trimparts.py"), src, os.path.join(folder, name + "_1st.nif"), "--keep", keep], check=True, capture_output=True)
        print("  %s_1st.nif: %d of %d parts kept" % (name, n - len(drop), n))


if __name__ == "__main__":
    main()

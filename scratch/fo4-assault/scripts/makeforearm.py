#!/usr/bin/env python3
"""The forearm armor's own material and texture, recoloured to the frames' plating (owner, 2026-12-03: "re-color to the same tone as the others"). Standard library.

  python3 -I makeforearm.py EXTRACTED MODDIR

EXTRACTED/matcmp holds materials/armor/metal/metalarmor1.bgsm, EXTRACTED/texcmp holds textures/armor/metal/metalarmor1_d.dds (the vanilla metal armor's diffuse, BC1)
and textures/actors/sentrybot/wastelandrobotkit_d.dds (the Wasteland plating's, BC3). Writes MODDIR/Textures/Assault/ForearmMetal_d.dds, the metal armor diffuse with every
colour multiplied by a per-channel gain that matches its average colour to the plating's (measured at a low mip level), and MODDIR/Materials/Assault/ForearmMetal.BGSM, the metal
armor material pointing at it (its normal and specular maps stay the vanilla ones: the forearm keeps the metal armor's own UVs). Recolouring a BC1 texture needs no decoding:
the two endpoints of every block are scaled, across all mips, and the block mode (four colours when c0 > c1) is kept. The forearm is not painted with the frame: the paint swap names
the wasteland material, which this is not. Output is game-derived: keep it out of every repo."""
import os
import struct
import sys

HEADER = 148               # DDS header plus the DX10 header
SATURATION = 0.5           # how much of the colour stays after the gain (owner: "un-brown it"): 1.0 keeps the metal armor's hue, 0 is grey


def rgb565(v):
    return ((v >> 11 & 31) * 255 / 31.0, (v >> 5 & 63) * 255 / 63.0, (v & 31) * 255 / 31.0)


def pack565(c):
    r, g, b = (max(0, min(255, x)) for x in c)
    return (int(round(r * 31 / 255.0)) << 11) | (int(round(g * 63 / 255.0)) << 5) | int(round(b * 31 / 255.0))


def block_pixels(b):
    c0, c1, idx = struct.unpack_from("<HHI", b, 0)
    a, bb = rgb565(c0), rgb565(c1)
    if c0 > c1:
        pal = [a, bb, tuple((2 * x + y) / 3 for x, y in zip(a, bb)), tuple((x + 2 * y) / 3 for x, y in zip(a, bb))]
    else:
        pal = [a, bb, tuple((x + y) / 2 for x, y in zip(a, bb)), (0, 0, 0)]
    return [pal[(idx >> (2 * i)) & 3] for i in range(16)]


def mean_colour(path, block_bytes, level=6, width=2048):
    """Average colour of a DDS at one mip level (BC1: 8 byte blocks; BC3: 16, the colour half last)."""
    d = open(path, "rb").read()
    off = HEADER
    for lv in range(level):
        w = max(1, width >> lv)
        off += ((w + 3) // 4) ** 2 * block_bytes
    w = max(1, width >> level)
    nb = ((w + 3) // 4) ** 2
    total, n = [0.0, 0.0, 0.0], 0
    for i in range(nb):
        blk = d[off + i * block_bytes: off + (i + 1) * block_bytes]
        for p in block_pixels(blk[block_bytes - 8:]):
            for k in range(3):
                total[k] += p[k]
            n += 1
    return [t / n for t in total]


def tone(rgb, gains):
    """The colour scaled per channel, then pulled toward its own luminance by (1 - SATURATION)."""
    r, g, b = (x * k for x, k in zip(rgb, gains))
    lum = 0.299 * r + 0.587 * g + 0.114 * b
    return (lum + SATURATION * (r - lum), lum + SATURATION * (g - lum), lum + SATURATION * (b - lum))


def recolour_bc1(data, gains):
    """The same texture with every colour scaled per channel, all mips, block modes kept."""
    out = bytearray(data[:HEADER])
    body = data[HEADER:]
    swapped = 0
    for off in range(0, len(body), 8):
        c0, c1, idx = struct.unpack_from("<HHI", body, off)
        four = c0 > c1
        n0 = pack565(tone(rgb565(c0), gains))
        n1 = pack565(tone(rgb565(c1), gains))
        if four and n0 <= n1:
            if n0 == n1:                         # four-colour mode needs c0 above c1: nudge, a one-step difference in blue
                n0 = n1 + 1 if n1 < 0xFFFF else n1
                n1 = n0 - 1
            else:
                n0, n1 = n1, n0
                idx = swap_pairs(idx, four=True)
                swapped += 1
        elif not four and n0 > n1:
            n0, n1 = n1, n0
            idx = swap_pairs(idx, four=False)
            swapped += 1
        out += struct.pack("<HHI", n0, n1, idx)
    return bytes(out), swapped


def swap_pairs(idx, four):
    """Exchange the two endpoints in a block's 2-bit indices: 0 <-> 1, and (four-colour mode only) 2 <-> 3."""
    out = 0
    for i in range(16):
        v = (idx >> (2 * i)) & 3
        v = {0: 1, 1: 0, 2: 3 if four else 2, 3: 2 if four else 3}[v]
        out |= v << (2 * i)
    return out


def main():
    extracted, mod = sys.argv[1], sys.argv[2]
    tex = os.path.join(extracted, "texcmp/textures")
    src = os.path.join(tex, "armor/metal/metalarmor1_d.dds")
    plating = os.path.join(tex, "actors/sentrybot/wastelandrobotkit_d.dds")
    have = mean_colour(src, 8)
    want = mean_colour(plating, 16)
    gains = [w / h for w, h in zip(want, have)]
    print("  forearm texture: metal armor mean (%.0f %.0f %.0f) -> plating (%.0f %.0f %.0f), gains (%.2f %.2f %.2f)" % (*have, *want, *gains))
    data, swapped = recolour_bc1(open(src, "rb").read(), gains)
    os.makedirs(os.path.join(mod, "Textures/Assault"), exist_ok=True)
    open(os.path.join(mod, "Textures/Assault/ForearmMetal_d.dds"), "wb").write(data)
    check = os.path.join(mod, "Textures/Assault/ForearmMetal_d.dds")
    print("  wrote %s (%d bytes, %d blocks reordered); mean now (%.0f %.0f %.0f)" % (check, len(data), swapped, *mean_colour(check, 8)))
    bgsm = open(os.path.join(extracted, "matcmp/materials/armor/metal/metalarmor1.bgsm"), "rb").read()
    old, new = b"Armor/Metal/MetalArmor1_d.dds", b"Assault/ForearmMetal_d.dds"
    a = struct.pack("<I", len(old) + 1) + old + b"\0"
    if bgsm.count(a) != 1:
        raise SystemExit("FAIL: the diffuse path is not in the metal armor material exactly once")
    os.makedirs(os.path.join(mod, "Materials/Assault"), exist_ok=True)
    open(os.path.join(mod, "Materials/Assault/ForearmMetal.BGSM"), "wb").write(bgsm.replace(a, struct.pack("<I", len(new) + 1) + new + b"\0"))
    print("  wrote Materials/Assault/ForearmMetal.BGSM")


if __name__ == "__main__":
    main()

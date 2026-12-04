#!/usr/bin/env python3
"""The Assault Frame's ground model, shown as the workbench and inventory hologram and when dropped (owner, 2026-12-04: "it could show a full body assaultron or the base headless frame").
The frame's own models are skinned to the player's skeleton, which does not show as an item, so this is a static copy: the built chassis body (without its wetsuit sleeves and collar) and the five
factory plates, vertices cut to the static layout (20 bytes), scaled down and centred, written into the shell of a vanilla static ground model (its root node, collision, shader and texture block
layout; the collision hull stays the folded suit's). Standard library, with Rhodes/scripts/nif/nifpreview and writeframe.

  python3 -I make_ground.py MODDIR GAME_GROUND_NIF

Output is game-derived: keep it out of every repo."""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
import nifpreview as n  # noqa: E402
import writeframe as WF  # noqa: E402

PARTS = ("AssaultChassis", "AssaultPlateChest", "AssaultPlateArmLeft", "AssaultPlateArmRight", "AssaultPlateLegLeft", "AssaultPlateLegRight")
SKIP = ("Sleeves", "Collar")                 # the wetsuit's navy forearm sleeves and collar
SCALE = 0.22
LIFT = 6.0                                   # the preview sat the model low: moved up, in the model's final units (owner, 2026-12-04)
STATIC_DESC = 0x0001B00000430205
OUT_NAME = "AssaultFrameGO.nif"


def shapes_of(path):
    nf = n.Nif(path)
    out = []
    for i, (kind, off, size) in enumerate(nf.blocks):
        if kind != "BSSubIndexTriShape":
            continue
        d = nf.d
        name = nf.string(struct.unpack_from("<i", d, off)[0])
        skin, shader, alpha, desc, nt, nv, ds = struct.unpack_from("<3iQIHI", d, off + 88)
        if desc != WF.SKINNED_LAYOUT or any(s in name for s in SKIP):
            continue
        body = off + 118
        verts = [d[body + 32 * k: body + 32 * k + 20] for k in range(nv)]
        faces = d[body + 32 * nv: body + 32 * nv + 6 * nt]
        sh = bytearray(WF.block_of(nf, shader))
        tex = bytes(WF.block_of(nf, struct.unpack_from("<i", sh, 40)[0]))
        material = nf.string(struct.unpack_from("<i", sh, 4)[0])
        tmpl = struct.unpack_from("<i", sh, WF.ROOT_MATERIAL)[0]
        out.append({"name": name, "verts": verts, "faces": faces, "nt": nt, "nv": nv, "shader": sh, "tex": tex, "material": material, "template": nf.string(tmpl) if tmpl >= 0 else None})
    return out


def main():
    mod, ground = sys.argv[1], sys.argv[2]
    folder = os.path.join(mod, "Meshes/Assault/Armor")
    shapes = []
    for part in PARTS:
        shapes += shapes_of(os.path.join(folder, part + ".nif"))
    # scale and centre: positions are half floats at the start of each 20 byte vertex (x, y, z, then the bitangent's x)
    # the factory rear plate's thin antenna stands above the shoulders and skews the centre (the model sat low in the preview): its triangles are dropped, and the centre, bounds
    # and bounding spheres come from the triangles that are kept
    for s in shapes:
        s["pts"] = [struct.unpack_from("<3e", v, 0) for v in s["verts"]]
    top = max(p[2] for s in shapes if "Chassis" in s["name"] for p in s["pts"])
    for s in shapes:
        tris = [struct.unpack_from("<3H", s["faces"], 6 * k) for k in range(s["nt"])]
        if "Plate" in s["name"]:
            tris = [t for t in tris if max(s["pts"][i][2] for i in t) <= top + 0.5]
        s["faces"] = b"".join(struct.pack("<3H", *t) for t in tris)
        s["nt"] = len(tris)
        s["used"] = sorted({i for t in tris for i in t})
    pts = [s["pts"][i] for s in shapes for i in s["used"]]
    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]
    mid = [(lo[k] + hi[k]) / 2 for k in range(3)]
    print("  ground model: %d shapes, bounds %s to %s" % (len(shapes), [round(x, 1) for x in lo], [round(x, 1) for x in hi]))
    tmpl = n.Nif(ground)
    flags = struct.unpack_from("<I", WF.block_of(tmpl, 4), 12)[0]
    strings = ["AssaultFrameGO", "BSX"]

    def string(s):
        if s not in strings:
            strings.append(s)
        return strings.index(s)
    blocks = [None, bytes(WF.block_of(tmpl, 1)), bytes(WF.block_of(tmpl, 2)), bytes(WF.block_of(tmpl, 3))]
    kinds = ["NiNode", "BSXFlags", "bhkNPCollisionObject", "bhkPhysicsSystem"]
    children = []
    for s in shapes:
        base = len(blocks)
        children.append(base)
        pts_new = []
        body = b""
        for v, p in zip(s["verts"], s["pts"]):
            q = [(p[k] - mid[k]) * SCALE + (LIFT if k == 2 else 0.0) for k in range(3)]
            body += struct.pack("<3e", *q) + v[6:]          # keeps the bitangent's x half (bytes 6 to 8), UV, normal, tangent
            pts_new.append(q)
        centre = WF.sphere([pts_new[i] for i in s["used"]])
        head = struct.pack("<iIiI13fi", string(s["name"]), 0, -1, flags, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1, 1, -1)
        shape = head + struct.pack("<4f3iQIHI", *centre, -1, base + 1, -1, STATIC_DESC, s["nt"], s["nv"], len(body) + len(s["faces"])) + body + s["faces"]
        sh = s["shader"]
        struct.pack_into("<i", sh, 4, string(s["material"]))
        struct.pack_into("<i", sh, WF.ROOT_MATERIAL, -1 if s["template"] is None else string(s["template"]))
        struct.pack_into("<I", sh, 16, struct.unpack_from("<I", sh, 16)[0] & ~WF.SKINNED_FLAG)
        struct.pack_into("<i", sh, 40, base + 2)
        blocks += [shape, bytes(sh), s["tex"]]
        kinds += ["BSTriShape", "BSLightingShaderProperty", "BSShaderTextureSet"]
    root = struct.pack("<i", 0) + struct.pack("<I", 1) + struct.pack("<i", 1) + struct.pack("<i", -1) + struct.pack("<I", 0x0e) + struct.pack("<3f", 0, 0, 0) \
        + struct.pack("<9f", 1, 0, 0, 0, 1, 0, 0, 0, 1) + struct.pack("<f", 1.0) + struct.pack("<i", 2) + struct.pack("<I", len(children)) + b"".join(struct.pack("<i", c) for c in children)
    blocks[0] = root
    before, after = WF.header_parts(tmpl.d)
    types = list(dict.fromkeys(kinds))
    data = bytearray(before + struct.pack("<I", len(blocks)) + after)
    data += struct.pack("<H", len(types))
    for t in types:
        data += struct.pack("<I", len(t)) + t.encode()
    data += struct.pack("<%dH" % len(kinds), *(types.index(t) for t in kinds))
    data += struct.pack("<%dI" % len(blocks), *(len(b) for b in blocks))
    data += struct.pack("<II", len(strings), max(len(x) for x in strings))
    for x in strings:
        data += struct.pack("<I", len(x)) + x.encode("latin1")
    data += struct.pack("<I", 0)
    for b in blocks:
        data += b
    data += WF.ints(1, 0)
    out = os.path.join(mod, "Meshes/Assault", OUT_NAME)
    with open(out, "wb") as f:
        f.write(data)
    check = n.Nif(out)
    got = list(check.shapes())
    if len(got) != len(shapes) or any(len(g["verts"]) != s["nv"] or len(g["tris"]) != s["nt"] for g, s in zip(got, shapes)):
        raise SystemExit("FAIL: the ground model does not read back as written")
    print("  wrote %s (%d bytes, %d vertices, %d triangles)" % (out, len(data), sum(s["nv"] for s in shapes), sum(s["nt"] for s in shapes)))




if __name__ == "__main__":
    main()

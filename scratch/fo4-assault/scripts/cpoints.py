"""Read BSConnectPoint blocks from a NIF (standard library). Parents: per point the parent bone, the point's name, a rotation quaternion, a translation and a scale;
Children: the names of the points the part attaches to. Layout read 2026-12-03 from the Automatron robot parts."""
import struct


def parents(nf):
    out = []
    for k, o, sz in nf.blocks:
        if k != "BSConnectPoint::Parents":
            continue
        d, p = nf.d, o
        p += 4                                   # the extra data's name
        cnt = struct.unpack_from("<I", d, p)[0]
        p += 4
        for _ in range(cnt):
            n1 = struct.unpack_from("<I", d, p)[0]; p += 4
            parent = d[p:p + n1].decode("latin1"); p += n1
            n2 = struct.unpack_from("<I", d, p)[0]; p += 4
            name = d[p:p + n2].decode("latin1"); p += n2
            rot = struct.unpack_from("<4f", d, p); p += 16
            tr = struct.unpack_from("<3f", d, p); p += 12
            sc = struct.unpack_from("<f", d, p)[0]; p += 4
            out.append({"parent": parent, "name": name, "rot": rot, "t": tr, "s": sc})
    return out


def children(nf):
    out = []
    for k, o, sz in nf.blocks:
        if k != "BSConnectPoint::Children":
            continue
        d, p = nf.d, o + 4
        skinned = d[p]; p += 1
        cnt = struct.unpack_from("<I", d, p)[0]; p += 4
        for _ in range(cnt):
            n1 = struct.unpack_from("<I", d, p)[0]; p += 4
            out.append(d[p:p + n1].decode("latin1")); p += n1
    return out

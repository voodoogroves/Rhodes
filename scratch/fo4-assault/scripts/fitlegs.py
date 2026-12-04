#!/usr/bin/env python3
"""Stealth set, round 1: the Assaultron's own legs (dlc01_legsassaultron) fitted to the vault suit body, as a picture.
  python3 -I fitlegs.py OUT.png [--clear 0.8] [--size 400] [--suit-push]
Uses fitlib.Body.leg (the frame's leg placement: same robot, same heights). Left as written; the right leg through the mirror.
Game-derived output: keep pictures and models out of every repo."""
import glob, os, sys
sys.path.insert(0, os.path.expanduser("~/Repos/Rhodes/scripts/nif"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nifpreview as n
import fitlib as F
import wrapmock as W

X = os.path.expanduser("~/Games/assault-build/extracted/")


def arg(name, default, cast=float):
    return cast(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default


def main():
    out, size, clear = sys.argv[1], arg("--size", 400, int), arg("--clear", 0.8)
    push = "--suit-push" in sys.argv
    body = n.Nif(W.SUIT)
    suit = W.suit_shape(body)
    verts, tris = suit["verts"], [tuple(t) for t in suit["tris"]]
    fit = F.Body(verts, clear=clear, tris=[(verts[a], verts[b], verts[c]) for a, b, c in tris])
    legs = n.Nif(glob.glob(X + "stealth-dominator/**/dlc01_legsassaultron.nif", recursive=True)[0])
    parts = [(10, (suit, tris))]
    for s in legs.shapes():
        s = dict(s)
        s["verts"] = [fit.leg(v, push) if v[0] <= 0 else F.mirror(fit.leg(F.mirror(v), push)) for v in s["verts"]]
        parts.append((1, (s, [tuple(t) for t in s["tris"]])))
    n.render(parts, size, out)
    print("foot (measured from the body):", {k: round(v, 2) for k, v in (fit.foot or {}).items()})


if __name__ == "__main__":
    main()

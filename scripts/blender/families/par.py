"""PAR / fixed wash: Bracket (stirrup) > Body (drum, connectors on the rear) > Lens.

Reads fixture/layout.py: STIRRUP, KNOB, BODY (drum spec, around the pivot), LENS.
Body is built from the pivot (tilt axis), Lens from its emitting face.
"""
from families import fixed, shapes

BODY_MATERIALS = ("front", "body", "panel", "vent")


def body_builder(L):
    return lambda bm, lod: shapes.drum(bm, L.BODY, lod, (0, 1, 2), 3)


def parts(L):
    return {"Bracket": (fixed.stirrup_builder(L), fixed.STIRRUP_MATERIALS),
            "Body": (body_builder(L), BODY_MATERIALS),
            "Lens": (lambda bm, lod: shapes.lens(bm, L.LENS, lod, 0), ("lens",))}


def thumbnail(L):
    return fixed.thumbnail(L)

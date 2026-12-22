"""PC / Fresnel: Bracket (stirrup) > Body (drum with a rear cap) > Lens (Fresnel rings
at the high level, or a plano-convex / pebble lens when LENS fresnel = 0).

Reads fixture/layout.py: STIRRUP, KNOB, BODY (drum spec), REAR (drum spec of the rear
cap or lamp house, None if the body is one drum), LENS.
"""
from families import fixed, shapes

BODY_MATERIALS = ("front", "body", "panel", "vent")


def body_builder(L):
    def build(bm, lod):
        shapes.drum(bm, L.BODY, lod, (0, 1, 2), 3)
        if L.REAR:
            shapes.drum(bm, L.REAR, lod, (2, 1, 2), 3)
    return build


def parts(L):
    return {"Bracket": (fixed.stirrup_builder(L), fixed.STIRRUP_MATERIALS),
            "Body": (body_builder(L), BODY_MATERIALS),
            "Lens": (lambda bm, lod: shapes.lens(bm, L.LENS, lod, 0), ("lens",))}


def thumbnail(L):
    return fixed.thumbnail(L)

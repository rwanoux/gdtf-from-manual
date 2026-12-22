"""Strobe: Bracket (stirrup) > Body (block, vents on the sides) > Lens (rectangular
emitting plate) or Segment n (references to one top-level Beam "Segment").

Reads fixture/layout.py: STIRRUP, KNOB, BODY (block: half_x, half_y, z0, z1, radius),
EMITTER (rect lens spec: half_x, half_y, depth) and its model name EMITTER_MODEL
("Lens" for one plate, "Segment" for segments).
"""
from families import details, fixed, shapes

BODY_MATERIALS = ("body", "panel", "vent")


def body_builder(L):
    b = L.BODY

    def build(bm, lod):
        shapes.block(bm, b["half_x"], b["half_y"], b["z0"], b["z1"], 0, b.get("radius", 0.0), lod)
        if lod == "high":   # vent slots on both long sides
            for sy in (-1, 1):
                lo = (-0.8 * b["half_x"], 0, b["z0"] + 0.25 * (b["z1"] - b["z0"]))
                hi = (0.8 * b["half_x"], 0, b["z0"] + 0.75 * (b["z1"] - b["z0"]))
                details.face_slots(bm, 1, sy, sy * b["half_y"], lo, hi, 12, 0, 2)
    return build


def parts(L):
    emitter = (lambda bm, lod: shapes.lens(bm, dict(L.EMITTER, shape="rect"), lod, 0), ("lens",))
    return {"Bracket": (fixed.stirrup_builder(L), fixed.STIRRUP_MATERIALS),
            "Body": (body_builder(L), BODY_MATERIALS), L.EMITTER_MODEL: emitter}


def thumbnail(L):
    return fixed.thumbnail(L)

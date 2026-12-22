"""Profile (ellipsoidal spot): Bracket (stirrup) > Body (lens tube, gate with four
shutter handles, lamp house) > Lens.

Reads fixture/layout.py: STIRRUP, KNOB, TUBE (drum spec, front toward -Z), GATE
(half, z0, z1: square block between tube and lamp house), SHUTTERS (length, width,
thickness, z offsets of the four handles), HOUSING (block: half_x, half_y, z0, z1,
radius), LENS. Everything is built from the pivot (balance point).
"""
from families import fixed, shapes
from mesh_kit import box

BODY_MATERIALS = ("front", "body", "panel", "vent", "metal")
B_FRONT, B_BODY, B_PANEL, B_VENT, B_METAL = range(5)
SIDES = ((1, 0), (0, 1), (-1, 0), (0, -1))   # +X, +Y, -X, -Y handles


def shutter_handles(bm, gate, shutters, mat):
    """Four handles out of the gate sides, each on its own plane (z offsets)."""
    length, half_w, half_t = shutters["length"], shutters["width"] / 2, shutters["thickness"] / 2
    zc = (gate["z0"] + gate["z1"]) / 2
    for (sx, sy), dz in zip(SIDES, shutters["z_offsets"]):
        z = zc + dz
        if sx:
            x0, x1 = sorted((sx * gate["half"], sx * (gate["half"] + length)))
            box(bm, (x0, -half_w, z - half_t), (x1, half_w, z + half_t), mat)
        else:
            y0, y1 = sorted((sy * gate["half"], sy * (gate["half"] + length)))
            box(bm, (-half_w, y0, z - half_t), (half_w, y1, z + half_t), mat)


def body_builder(L):
    h, g = L.HOUSING, L.GATE

    def build(bm, lod):
        shapes.block(bm, h["half_x"], h["half_y"], h["z0"], h["z1"], B_BODY, h.get("radius", 0.0), lod)
        shapes.drum(bm, L.TUBE, lod, (B_FRONT, B_BODY, B_BODY), B_VENT)
        shapes.block(bm, g["half"], g["half"], g["z0"], g["z1"], B_PANEL, 0.0, lod)
        shutter_handles(bm, g, L.SHUTTERS, B_METAL)
    return build


def parts(L):
    return {"Bracket": (fixed.stirrup_builder(L), fixed.STIRRUP_MATERIALS),
            "Body": (body_builder(L), BODY_MATERIALS),
            "Lens": (lambda bm, lod: shapes.lens(bm, L.LENS, lod, 0), ("lens",))}


def thumbnail(L):
    return fixed.thumbnail(L, tilt=-45.0)

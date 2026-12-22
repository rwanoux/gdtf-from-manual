"""Blinder: Bracket (stirrup) > Body (block behind the cells) > Cell n (references to one
top-level Beam "Cell": square bezel and reflector cup around a lamp).

Reads fixture/layout.py: STIRRUP, KNOB, BODY (block: half_x, half_y, z0, z1, radius),
CELL (half, radius, depth). Cells tile the front: their front at z = 0 of the cell, the
cup going back into the body.
"""
from families import fixed, shapes
from mesh_kit import box, circle_points, lathe, quad_strip

BODY_MATERIALS = ("body", "panel", "vent")
CELL_MATERIALS = ("panel", "reflector", "led")
CELL_ROUND = {"default": 8, "high": 32}   # multiples of 8: the bezel corners fall on vertices


def square_ring(half, segments):
    """Points of a square of half size `half`, on the rays of circle_points(segments):
    with segments a multiple of 8 the corners fall on vertices."""
    ring = []
    for x, y in circle_points(1.0, segments):
        scale = half / max(abs(x), abs(y))
        ring.append((x * scale, y * scale))
    return ring


def framed_cup(bm, spec, lod, mats=(0, 1, 2)):
    half, r, depth = spec["half"], spec["radius"], spec["depth"]
    if lod == "low":
        box(bm, (-half, -half, 0.0), (half, half, depth), mats[0], skip=("+z",))
        return
    n = CELL_ROUND[lod]
    square = [bm.verts.new((x, y, 0.0)) for x, y in square_ring(half, n)]
    back = [bm.verts.new((x, y, depth)) for x, y in square_ring(half, n)]
    rim = [bm.verts.new((x, y, 0.0)) for x, y in circle_points(r, n)]
    quad_strip(bm, square, back, mats[0])
    quad_strip(bm, rim, square, mats[0])
    lamp = spec.get("lamp_r", 0.3 * r)
    lathe(bm, [(r, 0.0), (lamp, depth), (0, depth)], n, [mats[1], mats[2]])


def body_builder(L):
    b = L.BODY
    return lambda bm, lod: shapes.block(bm, b["half_x"], b["half_y"], b["z0"], b["z1"], 0, b.get("radius", 0.0), lod)


def parts(L):
    return {"Bracket": (fixed.stirrup_builder(L), fixed.STIRRUP_MATERIALS),
            "Body": (body_builder(L), BODY_MATERIALS),
            "Cell": (lambda bm, lod: framed_cup(bm, L.CELL, lod), CELL_MATERIALS)}


def thumbnail(L):
    return fixed.thumbnail(L)


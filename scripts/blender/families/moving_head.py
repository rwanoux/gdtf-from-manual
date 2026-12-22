"""Moving head: Base (rounded block, feet, side handles, pan bearing) > Yoke (U) > Head
(drum with tilt hubs) > Lens; optional omega brackets (box contents).

Reads fixture/layout.py: BASE, FEET, HANDLES (or None), BEARING, YOKE, HUB, HEAD, LENS,
OMEGA (or None), LEG_HEIGHT. Each model is built in its own geometry frame (GDTF
hanging axes): Base from the base plate (z = 0), Yoke from the pan axis, Head from the
tilt axis, Lens from its emitting face.
"""
from families import details, shapes

B_BODY, B_PANEL, B_RUBBER, B_VENT, B_METAL = range(5)
BASE_MATERIALS = ("body", "panel", "rubber", "vent", "metal")
Y_BODY, Y_VENT, Y_METAL = range(3)
YOKE_MATERIALS = ("body", "vent", "metal")
H_FRONT, H_BODY, H_REAR, H_VENT, H_METAL = range(5)
HEAD_MATERIALS = ("front", "body", "panel", "vent", "metal")


def base_builder(L):
    b = L.BASE

    def build(bm, lod):
        shapes.block(bm, b["half_x"], b["half_y"], -b["height"], 0.0, B_BODY, b.get("radius", 0.0), lod)
        if lod == "high":   # side louvres, cut before the handles touch the side faces
            for sx in (-1, 1):
                details.face_slots(bm, 0, sx, sx * b["half_x"], (0, -0.6 * b["half_y"], -0.85 * b["height"]),
                                   (0, 0.6 * b["half_y"], -0.15 * b["height"]), 8, 1, B_VENT)
        details.bearing(bm, L.BEARING, lod, B_BODY)
        details.feet(bm, L.FEET, lod, B_RUBBER)
        if L.HANDLES:
            details.side_handles(bm, L.HANDLES, lod, B_BODY)
    return build


def yoke_builder(L):
    y, hub = L.YOKE, L.HUB

    def build(bm, lod):
        shapes.u_bracket(bm, y, lod, Y_BODY)
        details.pivot_discs(bm, y["outer_x"] - 0.001, y["outer_x"] + hub["proud"], y["pivot_z"], hub["radius"], lod, Y_BODY)
        if lod == "high":   # vents on the crossbar front and rear faces
            for sy in (-1, 1):
                details.face_slots(bm, 1, sy, sy * y["half_y"], (-0.5 * (y["outer_x"] - y["arm"]), 0, -0.8 * y["top"]),
                                   (0.5 * (y["outer_x"] - y["arm"]), 0, -0.2 * y["top"]), 10, 0, Y_VENT)
    return build


def head_builder(L):
    h, y = L.HEAD, L.YOKE

    def build(bm, lod):
        shapes.drum(bm, h, lod, (H_FRONT, H_BODY, H_REAR), H_VENT)
        inner_x = y["outer_x"] - y["arm"]
        details.pivot_discs(bm, h["radius"] - 0.002, inner_x - 0.002, 0.0, h.get("hub_r", 0.025), lod, H_METAL)
    return build


def lens_builder(L):
    return lambda bm, lod: shapes.lens(bm, L.LENS, lod, 0)


def omega_builder(L):
    return lambda bm, lod: details.omega(bm, L.OMEGA, lod, 0)


def parts(L):
    table = {"Base": (base_builder(L), BASE_MATERIALS), "Yoke": (yoke_builder(L), YOKE_MATERIALS),
             "Head": (head_builder(L), HEAD_MATERIALS), "Lens": (lens_builder(L), ("lens",))}
    if getattr(L, "OMEGA", None):
        table["Omega bracket"] = (omega_builder(L), ("metal",))
    return table


def thumbnail(L):
    """Standing on its feet, head tilted to face the camera."""
    return dict(axes={"Yoke": ("Z", 0.0), "Head": ("X", -90.0)}, standing=True,
                leg_height=L.FEET["height"], direction=(0.35, -1.0, 0.25))

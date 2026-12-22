"""LED bar / batten: Body (long block with end caps, origin on its top face) > Pixel n
(references to one top-level Beam "Pixel"), omega brackets on top, connectors on the
end caps.

Reads fixture/layout.py: BODY (half_x = half length, half_y, height, radius), END_CAP
(thickness, proud: how much the caps stand off the body), PIXEL (lens spec: rect,
round or hex), OMEGA (or None). The body hangs from z = 0 down to -height; the pixels
face -Z on its bottom.
"""
from families import details, shapes
from mesh_kit import loft, placed, rounded_rect_points

BODY_MATERIALS = ("body", "panel", "vent")


def body_builder(L):
    """Extrusion between two end caps; the caps stand `proud` off it on the four long
    faces and carry the extremes of the model at every level."""
    b, cap = L.BODY, L.END_CAP

    def build(bm, lod):
        inner = b["half_x"] - cap["thickness"]
        shapes.block(bm, inner, b["half_y"] - cap["proud"], -b["height"] + cap["proud"], -cap["proud"], 0, 0.0, lod)
        for sx in (-1, 1):
            end_cap(bm, *sorted((sx * inner, sx * b["half_x"])), b, lod)
    return build


def end_cap(bm, x0, x1, b, lod):
    """Block from x0 to x1, its long edges rounded (YZ outline lofted along X)."""
    radius = b.get("radius", 0.0)
    steps = shapes.CORNER_STEPS[lod] if radius else 0
    outline = rounded_rect_points(b["height"] / 2, b["half_y"], radius, steps)   # (-z, y) about the centre
    loft(bm, [(x0, outline), (x1, outline)], 1, transform=placed(0.0, 0.0, -b["height"] / 2, rot_y=90.0))


def parts(L):
    table = {"Body": (body_builder(L), BODY_MATERIALS),
             "Pixel": (lambda bm, lod: shapes.lens(bm, L.PIXEL, lod, 0), ("lens",))}
    if getattr(L, "OMEGA", None):
        table["Omega bracket"] = (lambda bm, lod: details.omega(bm, L.OMEGA, lod, 0), ("metal",))
    return table


def thumbnail(L):
    """Lying on its brackets, pixels up, seen from the front and above."""
    height = L.OMEGA["height"] if getattr(L, "OMEGA", None) else 0.0
    return dict(axes={}, standing=True, leg_height=height, direction=(0.35, -1.0, 0.8))
